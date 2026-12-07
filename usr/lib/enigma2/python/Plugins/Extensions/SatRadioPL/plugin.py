# -*- coding: utf-8 -*-
# SatRadioPL
# Version: 1.2.0
# Author: jackin
# Copyright (c) 2026 jackin
# Developed with assistance from ChatGPT (OpenAI)

import os
import signal
from Plugins.Plugin import PluginDescriptor
from Screens.Screen import Screen
from Components.MenuList import MenuList
from Components.ActionMap import ActionMap
from Components.Label import Label
from enigma import eConsoleAppContainer, eTimer

STATIONS = [
    ("Jedynka", "jedynka"),
    ("Dwójka", "dwojka"),
    ("Trójka", "trojka"),
    ("Polskie Radio 24", "pr24"),
    ("Polonia (angielski)", "polonia"),
    ("Polonia (ukraiński)", "polonia-ua"),
    ("Jedynka AM", "jedynka-am"),
]

PIDS = {"jedynka":2010,"dwojka":2020,"trojka":2030,"pr24":2040,
        "polonia":2050,"polonia-ua":2050,"jedynka-am":2060}

class SatRadioPL(Screen):
    skin = """
    <screen name="SatRadioPL" position="center,center" size="700,600" title="SatRadioPL">
        <widget name="list" position="30,30" size="640,230" scrollbarMode="showOnDemand" />
        <widget name="pshead" position="30,275" size="640,30" font="Regular;20" halign="center" />
        <widget name="ps" position="30,310" size="640,65" font="Regular;48" halign="center" valign="center" foregroundColor="#00FF88" />
        <widget name="status" position="30,395" size="640,40" font="Regular;24" />
        <widget name="tech" position="30,440" size="640,30" font="Regular;20" />
        <widget name="rdshead" position="30,485" size="640,30" font="Regular;21" halign="center" />
        <widget name="rds" position="30,520" size="640,70" font="Regular;18" />
    </screen>
    """
    def __init__(self, session):
        Screen.__init__(self, session)
        self["list"] = MenuList(STATIONS)
        self["status"] = Label("OK - uruchom   EXIT - wyjście")
        self["tech"] = Label("")
        self["pshead"] = Label("RDS PS")
        self["ps"] = Label("--------")
        self["rdshead"] = Label("RADIOTEXT")
        self["rds"] = Label("")
        self.container = None
        self.currentPid = 0
        self.techTimer = eTimer()
        self.techTimer.callback.append(self.updateTech)
        self["actions"] = ActionMap(["OkCancelActions"], {"ok":self.play,"cancel":self.close}, -1)

    def stopAudio(self):
        self.techTimer.stop()
        if self.container is not None:
            self.container.kill()
            self.container = None
        for pid in os.listdir("/proc"):
            if not pid.isdigit():
                continue
            try:
                args = open("/proc/" + pid + "/cmdline", "rb").read().split(b"\x00")
                if b"/usr/bin/satradiopl-demux.py" in args or b"/usr/bin/satradiopl-live" in args:
                    os.kill(int(pid), signal.SIGTERM)
            except (OSError, ValueError):
                pass
        for path in ("/tmp/satradiopl-ps", "/tmp/satradiopl-rds", "/tmp/satradiopl-bitrate"):
            try:
                os.unlink(path)
            except OSError:
                pass

    def play(self):
        item = self["list"].getCurrent()
        if not item:
            return
        name, station = item
        self.currentPid = PIDS[station]
        self.stopAudio()
        self["ps"].setText("--------")
        self["status"].setText("Odtwarzanie: " + name)
        self["tech"].setText("AAC-LC | 48 kHz | Stereo | PID %d" % self.currentPid)
        self["rds"].setText("")
        self.techTimer.start(1000, False)
        self.container = eConsoleAppContainer()
        self.container.execute("/usr/bin/satradiopl-live " + station)

    def updateTech(self):
        try:
            ps = open("/tmp/satradiopl-ps").read()[:8].strip()
            self["ps"].setText(ps or "--------")
        except Exception:
            self["ps"].setText("--------")
        try:
            bitrate = open("/tmp/satradiopl-bitrate").read().strip()
            if bitrate:
                self["tech"].setText("AAC-LC | 48 kHz | Stereo | %s kb/s | PID %d" % (bitrate, self.currentPid))
        except:
            pass
        try:
            rt = open("/tmp/satradiopl-rds").read().strip()
        except:
            rt = ""
        rt = rt.replace("\x00", "").replace("\r", " ").replace("\n", " ").strip()
        if len(rt) > 54:
            cut = rt.rfind(" ", 0, 55)
            if cut > 0:
                rt = rt[:cut].strip() + "\n" + rt[cut+1:].strip()
        self["rds"].setText(rt)

    def close(self):
        self.stopAudio()
        Screen.close(self)

def main(session, **kwargs):
    session.open(SatRadioPL)


from enigma import iPlayableService

FEED_REF = "1:0:C:1:A:7:46B10B:0:0:0:"
_monitor = None

class SatRadioPLMonitor:
    def __init__(self, session):
        self.session = session
        self.lastRef = ""
        self.opened = False
        self.timer = eTimer()
        self.timer.callback.append(self.check)
        session.nav.event.append(self.event)

    def event(self, ev):
        if ev == iPlayableService.evStart:
            self.timer.start(800, True)

    def check(self):
        ref = self.session.nav.getCurrentlyPlayingServiceReference()
        current = ref.toString().upper() if ref else ""
        if current == self.lastRef:
            return
        if current.startswith(FEED_REF.upper()):
            service = self.session.nav.getCurrentService()
            frontend = service.frontendInfo() if service else None
            status = frontend.getFrontendStatus() if frontend else {}
            if not status or not status.get("tuner_locked"):
                self.timer.start(500, True)
                return
        self.lastRef = current
        if current.startswith(FEED_REF.upper()) and not self.opened:
            self.opened = True
            self.session.openWithCallback(self.closed, SatRadioPL)

    def closed(self, *args):
        self.opened = False

def sessionstart(reason, **kwargs):
    global _monitor
    session = kwargs.get("session")
    if reason == 0 and session is not None and _monitor is None:
        _monitor = SatRadioPLMonitor(session)

def Plugins(**kwargs):
    return [
        PluginDescriptor(
            name="SatRadioPL",
            description="Dosyly Polskiego Radia z DVB-IP/MPE",
            where=PluginDescriptor.WHERE_PLUGINMENU,
            fnc=main
        ),
        PluginDescriptor(
            where=PluginDescriptor.WHERE_SESSIONSTART,
            fnc=sessionstart
        )
    ]
