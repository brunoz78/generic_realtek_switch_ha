"""Tests for the RTLPlayground client.

Parser tests use JSON in the format of the firmware's httpd/page_impl.c;
the session tests run the client against a small fake switch.
"""
import asyncio
import json
import pathlib

import aiohttp
import pytest
from aiohttp import web
from aiohttp.test_utils import TestServer

from generic_realtek_switch import rtlplayground
from generic_realtek_switch.rtlplayground import AuthFailed, RtlPlaygroundClient, detect_rtlplayground

FIXTURES = pathlib.Path(__file__).parent / "fixtures" / "rtlplayground_swtgw218as"
INFO = json.loads((FIXTURES / "information.json").read_text(encoding="utf-8"))
STATUS = json.loads((FIXTURES / "status.json").read_text(encoding="utf-8"))
# The same switch with the reshaped API (logicog/RTLPlayground#768)
PORTS = json.loads((FIXTURES / "ports.json").read_text(encoding="utf-8"))
TRAFFIC = json.loads((FIXTURES / "traffic.json").read_text(encoding="utf-8"))


def parse():
    return RtlPlaygroundClient(None, "192.0.2.21", "1234").parse(INFO, STATUS)


# ── Parser ─────────────────────────────────────────────────────────────────

def test_device_info():
    d = parse()
    assert d.model == "SWTGW218AS 8+1 Managed Switch"
    assert d.mac == "00:00:5e:00:53:21"
    assert d.firmware == "RTLPlayground v0.1.0-f0aea3d-de.89fcc68"
    assert d.temperature == 46.2
    assert d.hostname == "rtlplayground"
    assert d.uptime == ""


def test_ports_state_and_speed():
    d = parse()
    assert [p.port for p in d.ports] == [str(n) for n in range(1, 10)]
    got = {p.port: (p.status, p.speed) for p in d.ports}
    assert got["1"] == ("up", "2500M")
    assert got["2"] == ("up", "1000M")
    assert got["3"] == ("down", "")
    assert got["4"] == ("disable", "Disabled")
    assert got["5"] == ("up", "10M")
    assert got["6"] == ("up", "100M")
    assert got["7"] == ("up", "5000M")
    # SFP slot without module: "enabled" 0 means empty slot, not disabled
    assert got["9"] == ("down", "")


def test_counters_and_names():
    ports = {p.port: p for p in parse().ports}
    assert ports["1"].tx_packets == 0x1A2B3C
    assert ports["1"].rx_errors == 3
    assert ports["6"].rx_packets == 0x1FFFFFFFF  # 64-bit counter
    assert ports["1"].name == "NAS"
    assert ports["5"].name == "Velux"
    # Not reported by RTLPlayground: no entities for these
    assert all(p.duplex is None and p.flow_control is None for p in ports.values())
    assert all(p.tx_bytes is None and p.rx_bytes is None for p in ports.values())


def test_sfp_module():
    status = [dict(s) for s in STATUS]
    status[8].update(enabled=1, link=5, sfp_vendor="FS      ", sfp_model="SFP-10GSR-85  ")
    sfp = RtlPlaygroundClient(None, "192.0.2.21", "1234").parse(INFO, status).ports[8]
    assert (sfp.status, sfp.speed, sfp.sfp_module) == ("up", "10G", "FS SFP-10GSR-85")


def test_sfp_cage_is_marked():
    ports = RtlPlaygroundClient(None, "192.0.2.21", "1234").parse(INFO, STATUS).ports
    assert [p.sfp for p in ports] == [bool(s.get("isSFP")) for s in STATUS]
    assert ports[8].sfp and not ports[0].sfp


def test_reshaped_api_gives_the_same_ports():
    old = parse().ports
    new = RtlPlaygroundClient(None, "192.0.2.21", "1234").parse(
        INFO, rtlplayground._merge_ports(PORTS, TRAFFIC)
    ).ports
    assert [(p.port, p.status, p.speed, p.name, p.sfp) for p in new] == [
        (p.port, p.status, p.speed, p.name, p.sfp) for p in old
    ]
    assert [(p.tx_packets, p.rx_packets, p.tx_errors, p.rx_errors) for p in new] == [
        (p.tx_packets, p.rx_packets, p.tx_errors, p.rx_errors) for p in old
    ]


def test_reshaped_api_sfp_module():
    ports = [dict(p) for p in PORTS]
    traffic = [dict(t) for t in TRAFFIC]
    ports[8].update(enabled=True, sfp_vendor="FS      ", sfp_model="SFP-10GSR-85  ")
    traffic[8].update(link="10G")
    sfp = RtlPlaygroundClient(None, "192.0.2.21", "1234").parse(
        INFO, rtlplayground._merge_ports(ports, traffic)
    ).ports[8]
    assert (sfp.status, sfp.speed, sfp.sfp_module) == ("up", "10G", "FS SFP-10GSR-85")


def test_negative_and_missing_temperature():
    assert rtlplayground._temperature("-3.5 C") == -3.5
    assert rtlplayground._temperature(None) is None
    assert rtlplayground._temperature("") is None


# ── Against a fake switch ──────────────────────────────────────────────────

class FakeSwitch:
    """Like the real firmware: one session at a time, or up to `slots` with
    newer firmware, the least recently created one replaced first."""

    def __init__(self, password="1234", slots=1, reshaped=False, new_cli=False):
        self.password = password
        self.reshaped = reshaped
        self.new_cli = new_cli
        self.slots = slots
        self.sessions = []
        self.logins = 0
        self.reset = False
        self.uploaded = None
        self.info = dict(INFO)
        self.refuse_upload = False
        self.cmds = []

    @property
    def session(self):
        return self.sessions[-1] if self.sessions else None

    @session.setter
    def session(self, value):
        self.sessions = [value]

    def _add(self, sid):
        self.sessions = (self.sessions + [sid])[-self.slots:]

    def restart(self):
        self.sessions = []

    def app(self):
        app = web.Application()
        app.router.add_get("/login.html", self.login_page)
        app.router.add_post("/login", self.login)
        app.router.add_get("/information.json", self.json(lambda: self.info))
        if self.reshaped:
            app.router.add_get("/ports.json", self.json(PORTS))
            app.router.add_get("/traffic.json", self.json(TRAFFIC))
        else:
            app.router.add_get("/status.json", self.json(STATUS))
        app.router.add_get("/reset", self.do_reset)
        app.router.add_post("/upload", self.upload)
        app.router.add_post("/cmd", self.cmd)
        return app

    async def cmd(self, request):
        if request.cookies.get("session") not in self.sessions:
            return web.Response(status=401)
        body = await request.text()
        if not body.startswith("port ") or body.split()[1] not in {"1", "2", "3", "4", "5", "6", "7", "8"}:
            return web.Response(status=400, text="Port/command missing: port <port> [show|on|off]\n")
        if body.split()[2] not in ({"up", "down"} if self.new_cli else {"on", "off"}):
            return web.Response(status=400, text="Invalid command\n")
        self.cmds.append(body)
        return web.Response(text="OK\n")

    async def login_page(self, request):
        return web.Response(text="<p id=sub>RTLPlayground management interface</p>", content_type="text/html")

    async def login(self, request):
        form = await request.post()
        if form.get("pwd") != self.password:
            raise web.HTTPFound("login.html")
        self.logins += 1
        self._add(f"s{self.logins:015d}")
        resp = web.HTTPFound("index.html")
        resp.headers["Set-Cookie"] = f"session={self.session}; SameSite=Strict"
        raise resp

    def json(self, payload):
        async def handler(request):
            if request.cookies.get("session") not in self.sessions:
                return web.Response(status=401)
            return web.json_response(payload() if callable(payload) else payload)
        return handler

    async def do_reset(self, request):
        self.reset = True
        request.transport.close()  # the switch resets without answering
        return web.Response()

    async def upload(self, request):
        if request.cookies.get("session") not in self.sessions:
            return web.Response(status=401)
        if self.refuse_upload:
            return web.Response(status=400, text="Checksum error")
        form = await request.post()
        self.uploaded = form["uploadedfile"].file.read()
        return web.Response(text="OK")

    def browser_login(self):
        self.logins += 1
        self._add("browser")


def run(fake, coro_fn):
    async def main():
        server = TestServer(fake.app(), host="127.0.0.1")
        await server.start_server()
        try:
            async with aiohttp.ClientSession() as session:
                client = RtlPlaygroundClient(session, "127.0.0.1", "1234", http_port=server.port)
                return await coro_fn(session, client, server.port)
        finally:
            await server.close()
    return asyncio.run(main())


def no_delay(monkeypatch):
    monkeypatch.setattr(rtlplayground, "_REQUEST_DELAY", 0)
    monkeypatch.setattr(rtlplayground, "_RETRY_DELAY", 0)


def test_detect_and_scrape(monkeypatch):
    no_delay(monkeypatch)
    fake = FakeSwitch()

    async def go(session, client, port):
        assert await detect_rtlplayground(session, "127.0.0.1", port) is True
        return await client.scrape()

    d = run(fake, go)
    assert d.available and len(d.ports) == 9 and fake.logins == 2


def test_scrape_reshaped_api(monkeypatch):
    no_delay(monkeypatch)
    fake = FakeSwitch(reshaped=True)

    async def go(session, client, port):
        first = await client.scrape()
        second = await client.scrape()
        return first, second, client._new_api

    first, second, new_api = run(fake, go)
    assert first.available and second.available and new_api
    assert {p.port: (p.status, p.speed) for p in second.ports}["1"] == ("up", "2500M")
    assert fake.logins == 2


def test_back_to_the_older_api(monkeypatch):
    no_delay(monkeypatch)
    fake = FakeSwitch()

    async def go(session, client, port):
        client._new_api = True  # as if the switch ran newer firmware before
        d = await client.scrape()
        return d, client._new_api

    d, new_api = run(fake, go)
    assert d.available and len(d.ports) == 9 and not new_api


def test_wrong_password(monkeypatch):
    no_delay(monkeypatch)
    fake = FakeSwitch(password="geheim")
    with pytest.raises(AuthFailed):
        run(fake, lambda s, c, p: c.scrape())


def test_session_kept_between_polls(monkeypatch):
    no_delay(monkeypatch)
    fake = FakeSwitch()

    async def go(session, client, port):
        await client.scrape()
        return await client.scrape()

    assert run(fake, go).available
    assert fake.logins == 2


def test_takeover_by_browser_pauses_polling(monkeypatch):
    no_delay(monkeypatch)
    fake = FakeSwitch()

    async def go(session, client, port):
        await client.scrape()
        fake.browser_login()                 # web UI logs in, our session is gone
        second = await client.scrape()
        third = await client.scrape()        # still paused, browser keeps its session
        return second, third

    second, third = run(fake, go)
    assert not second.available and not third.available
    assert fake.session == "browser"


def test_expired_session_relogs_in(monkeypatch):
    no_delay(monkeypatch)
    fake = FakeSwitch()

    async def go(session, client, port):
        await client.scrape()
        fake.session = "expired"
        client._last_ok -= 1000              # longer idle than the session timeout
        return await client.scrape()

    assert run(fake, go).available
    assert fake.logins == 4


def test_failed_poll_keeps_the_session(monkeypatch):
    no_delay(monkeypatch)
    fake = FakeSwitch(slots=4)

    async def go(session, client, port):
        await client.scrape()
        real = client._get_json

        async def down(path):
            raise asyncio.TimeoutError

        client._get_json = down
        failed = await client.scrape()
        client._get_json = real
        return failed, await client.scrape()

    failed, again = run(fake, go)
    assert not failed.available and again.available
    assert fake.logins == 2              # no new login, the session slots are not used up


def test_reboot(monkeypatch):
    no_delay(monkeypatch)
    fake = FakeSwitch()

    async def go(session, client, port):
        await client.scrape()
        return await client.reboot()

    assert run(fake, go) is True
    assert fake.reset


def test_port_off_and_on(monkeypatch):
    no_delay(monkeypatch)
    fake = FakeSwitch()

    async def go(session, client, port):
        await client.scrape()
        await client.set_port_enabled("3", False)
        await client.set_port_enabled("3", True)

    run(fake, go)
    assert fake.cmds == ["port 3 off", "port 3 on"]
    assert fake.logins == 2              # the polling session was used


def test_port_off_and_on_with_the_reworked_cli(monkeypatch):
    no_delay(monkeypatch)
    fake = FakeSwitch(new_cli=True)

    async def go(session, client, port):
        await client.scrape()
        await client.set_port_enabled("3", False)
        await client.set_port_enabled("3", True)

    run(fake, go)
    assert fake.cmds == ["port 3 down", "port 3 up"]
    assert fake.logins == 2


def test_port_switch_follows_a_firmware_update(monkeypatch):
    no_delay(monkeypatch)
    fake = FakeSwitch()

    async def go(session, client, port):
        await client.scrape()
        await client.set_port_enabled("3", False)
        fake.new_cli = True
        await client.set_port_enabled("3", True)
        fake.new_cli = False
        await client.set_port_enabled("3", False)

    run(fake, go)
    assert fake.cmds == ["port 3 off", "port 3 up", "port 3 off"]


def test_port_switch_logs_in_again_after_takeover(monkeypatch):
    no_delay(monkeypatch)
    fake = FakeSwitch()

    async def go(session, client, port):
        await client.scrape()
        fake.browser_login()                 # web UI took the only session
        assert not (await client.scrape()).available
        await client.set_port_enabled("2", False)
        return await client.scrape()         # polling resumes right away

    assert run(fake, go).available
    assert fake.cmds == ["port 2 off"]


def test_port_switch_rejected(monkeypatch):
    no_delay(monkeypatch)
    fake = FakeSwitch()

    async def go(session, client, port):
        await client.scrape()
        await client.set_port_enabled("12", False)

    with pytest.raises(RuntimeError, match="Port/command missing"):
        run(fake, go)


def test_several_sessions_browser_does_not_pause(monkeypatch):
    no_delay(monkeypatch)
    fake = FakeSwitch(slots=4)

    async def go(session, client, port):
        await client.scrape()
        fake.browser_login()                 # gets a session of its own
        return await client.scrape()

    assert run(fake, go).available
    assert "browser" in fake.sessions


def test_several_sessions_restart_relogs_in_at_once(monkeypatch):
    no_delay(monkeypatch)
    fake = FakeSwitch(slots=4)

    async def go(session, client, port):
        await client.scrape()
        fake.restart()                       # all sessions gone, ours still fresh
        return await client.scrape()

    assert run(fake, go).available
    # two logins at the start (the probe), then one: known to have several sessions
    assert fake.logins == 3


def test_upload_firmware(monkeypatch):
    no_delay(monkeypatch)
    fake = FakeSwitch(slots=4)
    image = bytes(range(256)) * 2048

    async def go(session, client, port):
        await client.scrape()
        await client.upload_firmware(image)

    run(fake, go)
    assert fake.uploaded == image


def test_upload_refused(monkeypatch):
    no_delay(monkeypatch)
    fake = FakeSwitch(slots=4)
    fake.refuse_upload = True

    async def go(session, client, port):
        try:
            await client.upload_firmware(b"x" * 10)
        except RuntimeError as exc:
            return str(exc)

    assert "HTTP 400" in run(fake, go)


def test_uptime_and_boot_time(monkeypatch):
    no_delay(monkeypatch)
    fake = FakeSwitch(slots=4)
    info = fake.info
    info["uptime"] = "0x00015180"            # one day

    async def go(session, client, port):
        first = await client.scrape()
        info["uptime"] = "0x00015183"            # a later poll, same boot
        second = await client.scrape()
        info["uptime"] = "0x0000000a"            # rebooted
        third = await client.scrape()
        return first, second, third

    first, second, third = run(fake, go)
    assert first.uptime_seconds == 86400
    assert first.boot_time is not None
    assert second.boot_time == first.boot_time
    assert (third.boot_time - first.boot_time).total_seconds() > 86000


def test_no_uptime_on_older_firmware():
    d = parse()
    assert d.uptime_seconds is None and d.boot_time is None


def test_learned_macs():
    status = [dict(p) for p in STATUS]
    status[0]["macs"] = "0x21"
    status[1]["macs"] = "0x0"
    d = RtlPlaygroundClient(None, "192.0.2.21", "1234").parse(INFO, status)
    assert [p.learned_macs for p in d.ports[:3]] == [33, 0, None]


def test_no_learned_macs_on_older_firmware():
    assert all(p.learned_macs is None for p in parse().ports)


def test_install_firmware_waits_for_the_switch(monkeypatch):
    no_delay(monkeypatch)
    monkeypatch.setattr(rtlplayground, "_UPDATE_SETTLE", 0)
    fake = FakeSwitch(slots=4)
    image = bytes(range(256)) * 2048

    async def go(session, client, port):
        await client.scrape()
        back = await client.install_firmware(image)
        return back, await client.scrape()

    back, after = run(fake, go)
    assert back and after.available
    assert fake.uploaded == image


def test_pcb_name():
    client = RtlPlaygroundClient(None, "192.0.2.21", "1234")
    assert client.parse({**INFO, "pcb_ver": "PCB_SWTG118AS_V2_0_16029"}, STATUS).pcb == "PCB_SWTG118AS_V2_0_16029"
    assert client.parse({**INFO, "pcb_ver": "unknown"}, STATUS).pcb == ""
    assert client.parse({k: v for k, v in INFO.items() if k != "pcb_ver"}, STATUS).pcb == ""

def test_flash_size():
    client = RtlPlaygroundClient(None, "192.0.2.21", "1234")
    assert client.parse(INFO, STATUS).flash_size == 2 * 1024 * 1024
    assert client.parse({**INFO, "flash_size": "512 KB"}, STATUS).flash_size == 512 * 1024
    assert client.parse({**INFO, "flash_size": "16 MB"}, STATUS).flash_size == 16 * 1024 * 1024
    assert client.parse({**INFO, "flash_size": "unknown"}, STATUS).flash_size is None
    assert client.parse({k: v for k, v in INFO.items() if k != "flash_size"}, STATUS).flash_size is None
