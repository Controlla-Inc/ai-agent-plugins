# name=Song Rebuild
# supportedDevices=Rebuild In
# Adapted from jagdeepsinghdev/fl-studio-mcp e69bf93, MIT. See LICENSE.
import time, json, os, device
import midi, playlist, channels, mixer, plugins, transport
ROOT = os.path.expanduser("~/Documents/Image-Line/FL Studio/Settings/Hardware/Song Rebuild")
last = None
def OnMidiIn(event):
    event.handled = True

def OnIdle():
    global last
    try:
        src = ROOT + "/request.json"
        stamp = os.stat(src).st_mtime_ns
        if stamp == last:
            return
        last = stamp
        with open(src) as f:
            req = json.load(f)
        if abs(time.time()-req["time"]) > 4:
            return
        out = {"id":req["id"]}
        try:
            action = req["action"]
            if action == "state":
                out.update(handle_transport_get_bpm())
                out.update(handle_channels_get_all())
                out["playing"] = bool(transport.isPlaying())
            elif action == "serum":
                i=int(req["index"])
                if transport.isPlaying() or transport.isRecording() or i < 0 or i >= channels.channelCount(True):
                    raise ValueError("Check transport and channel")
                plugin=plugins.getPluginName(i,-1,True)
                if "serum" not in plugin.lower(): raise ValueError(plugin)
                n=int(req["param"])
                if not 0<=n<plugins.getParamCount(i,-1,True): raise ValueError("Index")
                name=plugins.getParamName(n,i,-1,True)
                value=float(req["value"])
                if name!=req["expected"] or not 0<=value<=1: raise ValueError(name)
                out.update(plugin=plugin,name=name,before=plugins.getParamValue(n,i,-1,True))
                plugins.setParamValue(value,n,i,-1,midi.PIM_None,True)
                out["after"]=plugins.getParamValue(n,i,-1,True)
            elif action=="layout":
                if transport.isPlaying() or transport.isRecording(): raise ValueError("Stop playback")
                rows=req["rows"]
                if not 1<=len(rows)<=16: raise ValueError("Invalid layout")
                for row in rows:
                    t,i,name,color=row
                    if not 1<=t<=16 or not 0<len(name)<=28 or not 0<=color<=16777215: raise ValueError(name)
                    if i!=-1 and not 0<=i<channels.channelCount(True): raise ValueError(i)
                for t,i,name,color in rows:
                    if i!=-1:
                        channels.setTargetFxTrack(i,t,True)
                        channels.setChannelName(i,name,True)
                        channels.setChannelColor(i,color,True)
                    mixer.setTrackName(t,name)
                    mixer.setTrackColor(t,color)
                    playlist.setTrackName(t,name)
                    playlist.setTrackColor(t,color)
                out["tracks"]=[[mixer.getTrackName(t),playlist.getTrackName(t)] for t,i,name,color in rows]
            elif action == "params":
                i = int(req["index"])
                if not 0 <= i < channels.channelCount(True):
                    raise ValueError("Unknown channel")
                out.update(handle_plugins_get_params(dict(index=i,max_params=100)))
            else:
                raise ValueError("Unsupported request")
        except Exception as e:
            out["error"] = str(e)
        with open(ROOT+"/reply.tmp","w") as f:
            json.dump(out,f)
    except FileNotFoundError:
        pass
    except Exception as exc:
        print("Song Rebuild request failed", str(exc))

def OnInit():
    print("Song Rebuild v3 loaded")
    try:
        with open(ROOT+"/ready","w") as f:
            f.write(str(time.time()))
        print("File connection ready")
    except Exception as exc:
        print("File connection unavailable", str(exc))
    if device.isAssigned():
        device.midiOutMsg(0xB0, 15, 119, 43)

def handle_transport_get_bpm() -> dict:
    """Read the project's real BPM. mixer.getCurrentTempo() returns BPM * 1000."""
    raw = mixer.getCurrentTempo()
    bpm = round(raw / 1000.0, 3)
    return {"bpm": bpm}


def handle_channels_get_all() -> dict:
    """Get info about all channels."""
    channels_list = []
    count = channels.channelCount(True)

    for i in range(count):
        channels_list.append({
            "index": i,
            "name": channels.getChannelName(i, True),
            "is_muted": channels.isChannelMuted(i, True) == 1,
            "is_selected": channels.isChannelSelected(i, True) == 1,
            "target_fx_track": channels.getTargetFxTrack(i, True),
        })

    return {"channels": channels_list}

def handle_plugins_get_params(params: dict) -> dict:
    """Get all plugin parameters."""
    index = params.get("index", 0)
    slot_index = params.get("slot_index", -1)
    use_global = params.get("use_global", True)
    max_params = params.get("max_params", 50)

    if slot_index >= 0:
        param_count = plugins.getParamCount(index, slot_index, True)
    else:
        param_count = plugins.getParamCount(index, -1, use_global)

    param_list = []
    for i in range(min(param_count, max_params)):
        try:
            if slot_index >= 0:
                name = plugins.getParamName(i, index, slot_index, True)
                value = plugins.getParamValue(i, index, slot_index, True)
                value_str = plugins.getParamValueString(i, index, slot_index, True)
            else:
                name = plugins.getParamName(i, index, -1, use_global)
                value = plugins.getParamValue(i, index, -1, use_global)
                value_str = plugins.getParamValueString(i, index, -1, use_global)

            param_list.append({
                "index": i,
                "name": name,
                "value": value,
                "value_string": value_str,
            })
        except Exception as e:
            print(f"Warning: could not read param {i}: {e}")
            continue

    return {"params": param_list}
