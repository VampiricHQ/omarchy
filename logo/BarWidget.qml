import QtQuick
import Quickshell
import Quickshell.Io
import qs.Commons
import qs.Ui

BarWidget {
  id: root
  moduleName: "vampiric.logo"
  implicitWidth: menu.implicitWidth
  implicitHeight: menu.implicitHeight
  FileView {
    id: selection
    path: Quickshell.env("HOME") + "/.local/state/omarchy/vampiric/bar-logo"
    watchChanges: true
    onFileChanged: reload()
  }
  readonly property string choice: selection.text().trim()
  readonly property string markName: /^[a-z0-9-]+ (still|animated)$/.test(choice)
                                    ? choice.split(" ")[0] : "vampiric-tech"
  readonly property bool animateMark: choice.endsWith(" animated") && Style.duration(100) > 0

  WidgetButton {
    id: menu
    anchors.fill: parent
    bar: root.bar
    labelVisible: false
    hasVisualContent: true
    horizontalMargin: 7.5
    fixedWidth: Style.spaceReal(23) + 2 * Style.spaceReal(horizontalMargin)
    tooltipText: "Omarchy menu · Right-click for a terminal"

    onPressed: function(button) {
      if (!root.bar) return
      if (button === Qt.RightButton) root.bar.run("xdg-terminal-exec")
      else if (button === Qt.MiddleButton) root.bar.run("vampiric-theme toggle")
      else root.bar.run("omarchy-shell shell toggle omarchy.menu '{\"menu\":\"root\"}'")
    }
    Image {
      id: markImage
      anchors.centerIn: parent
      width: Style.space(23)
      height: width
      sourceSize.width: 64
      sourceSize.height: 64
      source: Qt.resolvedUrl("marks/" + root.markName + ".svg")
      fillMode: Image.PreserveAspectFit
      // Qt's SVG image loader ignores CSS keyframes. Keep motion native to the bar.
      SequentialAnimation on scale {
        running: root.animateMark && root.visible
        loops: Animation.Infinite
        onRunningChanged: if (!running) markImage.scale = 1
        NumberAnimation { from: 1; to: 0.92; duration: Style.duration(185); easing.type: Easing.OutCubic }
        NumberAnimation { to: 1; duration: Style.duration(240); easing.type: Easing.OutCubic }
        PauseAnimation { duration: Style.duration(4375) }
      }
    }
  }
}
