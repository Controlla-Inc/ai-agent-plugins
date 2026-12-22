"""Exercise an unpacked skill against a simulated FL runtime in a temporary user folder."""
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
import importlib.util
import json
import os
import subprocess
import sys
import tempfile
import threading
import asyncio
from types import SimpleNamespace as NS
from unittest.mock import patch

scripts = Path(sys.argv[1]).resolve() / "scripts"
sys.path.insert(0, str(scripts))
import server
import setup_windows
import smoke_test
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client


async def check_mcp(folder):
    params = StdioServerParameters(command=sys.executable, args=[
        str(scripts / "server.py"), "--controller-dir", str(folder)])
    async with stdio_client(params) as (reader, writer):
        async with ClientSession(reader, writer) as client:
            await client.initialize()
            tools = await client.list_tools()
            assert {t.name for t in tools.tools} == {"fl_state","fl_parameters","fl_layout","fl_serum"}
            response = await client.call_tool("fl_state", {})
            assert not response.isError
            assert json.loads(response.content[0].text)["channels"][0]["name"] == "Keys 音"
            print("PASS MCP over stdio, tool discovery and state response")


def main():
    smoke_test.main()
    with tempfile.TemporaryDirectory() as tmp:
        user = Path(tmp) / "Music café 音楽" / "FL Studio"
        (user / "Settings").mkdir(parents=True)
        folder, changes = setup_windows.prepare(user)
        assert len(changes) == 2 and not folder.exists()
        if os.name == 'nt':
            subprocess.run([sys.executable, scripts / "setup_windows.py", "--user-data", user, "--install"], check=True)
        else:
            setup_windows.prepare(user, True)
        assert not setup_windows.prepare(user, True)[1]
        server.root = folder
        src = folder / "device_Rebuild.py"
        spec = importlib.util.spec_from_file_location("test_device", src)
        controller = importlib.util.module_from_spec(spec)
        playing = False
        values = [.25]
        names = {}
        track = NS(setTrackName=lambda t,n: names.update({t:n}),setTrackColor=lambda *a:None,
                   getTrackName=lambda t:names[t],getCurrentTempo=lambda:127000)
        modules = dict(midi=NS(PIM_None=0), device=NS(isAssigned=lambda:False),
          playlist=track, mixer=track, transport=NS(isPlaying=lambda:playing,isRecording=lambda:False),
          channels=NS(channelCount=lambda g:1,getChannelName=lambda *a:"Keys 音", isChannelMuted=lambda *a:0,
                      isChannelSelected=lambda *a:1,getTargetFxTrack=lambda *a:6),
          plugins=NS(getPluginName=lambda *a:"Serum 2",getParamCount=lambda *a:1,
                     getParamName=lambda *a:"Volume",getParamValue=lambda *a:values[0],
                     setParamValue=lambda v,*a:values.__setitem__(0,v),getParamValueString=lambda *a:str(values[0])))
        with patch.dict(sys.modules, modules):
            spec.loader.exec_module(controller)
        assert Path(controller.ROOT)==folder
        controller.OnInit()
        assert (folder / "ready").is_file()
        stop = threading.Event()
        def pump():
            while not stop.wait(.01):
                controller.OnIdle()
        worker = threading.Thread(target=pump,daemon=True)
        worker.start()
        try:
            (folder / "reply.tmp").write_text('{"id":"old"}')
            with ThreadPoolExecutor(max_workers=3) as pool:
                states = list(pool.map(lambda _:server.fl_state(),range(6)))
            assert all(s["bpm"]==127 and s["channels"][0]["name"]=="Keys 音" for s in states)
            assert server.fl_parameters(0)["params"][0]["name"]=="Volume"
            playing=True
            assert "error" in server.fl_serum(0,0,"Volume",.5)
            assert "error" in server.fl_layout([[1,-1,"Intro",0]])
            playing=False
            assert "error" in server.fl_serum(0,0,"Wrong",.5) and values==[.25]
            assert server.fl_serum(0,0,"Volume",.5)["after"]==.5
            assert server.fl_layout([[1,-1,"Intro",0]])["tracks"]==[["Intro","Intro"]]
            raw=subprocess.check_output([sys.executable,scripts/"server.py","--controller-dir",folder,"--check"],timeout=30)
            assert json.loads(raw)["bpm"]==127
            asyncio.run(asyncio.wait_for(check_mcp(folder), timeout=40))
        finally:
            stop.set()
            worker.join()
        src.write_bytes(b"# personal changes")
        try:
            setup_windows.prepare(user,True)
        except FileExistsError:
            assert src.read_bytes()==b"# personal changes"
        else:
            raise AssertionError("Changed controller was overwritten")
        print("PASS",sys.platform,"controller install, contention, state, parameters, layout, write guards, custom path and CLI")


if __name__ == "__main__":
    main()
