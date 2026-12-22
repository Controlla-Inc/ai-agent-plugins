"""Keep the virtual Rebuild In and Rebuild Out MIDI ports open on macOS. Needs no compiler."""
import ctypes as C
import sys
import time

if sys.platform != "darwin":
    raise SystemExit("macOS only. On Windows see references/windows.md.")

midi = C.CDLL("/System/Library/Frameworks/CoreMIDI.framework/CoreMIDI")
cf = C.CDLL("/System/Library/Frameworks/CoreFoundation.framework/CoreFoundation")
cf.CFStringCreateWithCString.restype = C.c_void_p
cf.CFStringCreateWithCString.argtypes = [C.c_void_p, C.c_char_p, C.c_uint32]
cf.CFStringGetCString.argtypes = [C.c_void_p, C.c_char_p, C.c_long, C.c_uint32]
cf.CFStringGetCString.restype = C.c_bool
cf.CFRelease.argtypes = [C.c_void_p]
cf.CFRunLoopRunInMode.argtypes = [C.c_void_p, C.c_double, C.c_bool]
UTF8 = 0x08000100
READ = C.CFUNCTYPE(None, C.c_void_p, C.c_void_p, C.c_void_p)
midi.MIDIGetNumberOfSources.restype = C.c_ulong
midi.MIDIGetSource.restype = C.c_uint32
midi.MIDIGetSource.argtypes = [C.c_ulong]
midi.MIDIObjectGetStringProperty.argtypes = [C.c_uint32, C.c_void_p, C.POINTER(C.c_void_p)]
midi.MIDIClientCreate.argtypes = [C.c_void_p, C.c_void_p, C.c_void_p, C.POINTER(C.c_uint32)]
midi.MIDISourceCreate.argtypes = [C.c_uint32, C.c_void_p, C.POINTER(C.c_uint32)]
midi.MIDIDestinationCreate.argtypes = [C.c_uint32, C.c_void_p, READ, C.c_void_p, C.POINTER(C.c_uint32)]
midi.MIDIObjectSetIntegerProperty.argtypes = [C.c_uint32, C.c_void_p, C.c_int32]


def text(s):
    return cf.CFStringCreateWithCString(None, s.encode(), UTF8)


def sources():
    names = []
    for i in range(midi.MIDIGetNumberOfSources()):
        ref = C.c_void_p()
        if midi.MIDIObjectGetStringProperty(midi.MIDIGetSource(i), text("name"), C.byref(ref)) == 0 and ref:
            buf = C.create_string_buffer(256)
            if cf.CFStringGetCString(ref, buf, 256, UTF8):
                names.append(buf.value.decode())
            cf.CFRelease(ref)
    return names


def serve():
    if "Rebuild In" in sources():
        print("Rebuild In is already open.")
        return
    client, source, dest = C.c_uint32(), C.c_uint32(), C.c_uint32()
    receive = READ(lambda *_: None)
    if (midi.MIDIClientCreate(text("Song Rebuild"), None, None, C.byref(client))
            or midi.MIDISourceCreate(client, text("Rebuild In"), C.byref(source))
            or midi.MIDIDestinationCreate(client, text("Rebuild Out"), receive, None, C.byref(dest))):
        raise SystemExit("macOS refused the virtual MIDI ports.")
    # Fixed IDs let FL Studio recognise the same ports after a restart.
    midi.MIDIObjectSetIntegerProperty(source, text("uniqueID"), 0x52656231)
    midi.MIDIObjectSetIntegerProperty(dest, text("uniqueID"), 0x52656232)
    print("Rebuild In and Rebuild Out are open.", flush=True)
    mode = C.c_void_p.in_dll(cf, "kCFRunLoopDefaultMode")
    while True:
        cf.CFRunLoopRunInMode(mode, 60.0, False)
        time.sleep(.2)


if __name__ == "__main__":
    if "--list" in sys.argv:
        print("\n".join(sources()))
    else:
        serve()
