import QtQuick
import qs.Commons
import qs.Ui

BarWidget {
  id: root
  moduleName: "vampiric.logo"
  implicitWidth: menu.implicitWidth
  implicitHeight: menu.implicitHeight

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
      anchors.centerIn: parent
      width: Style.space(23)
      height: width
      sourceSize.width: 64
      sourceSize.height: 64
      source: Qt.resolvedUrl("mark.svg")
      fillMode: Image.PreserveAspectFit
    }
  }
}
