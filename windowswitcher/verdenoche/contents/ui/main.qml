/*
 VerdeNoche window switcher (Alt+Tab): rounded cards with the app icon and
 title above a window thumbnail; the selected card gets a green frame.

 Based on KWin's "Thumbnail Grid" layout:
 SPDX-FileCopyrightText: 2020 Chris Holland <zrenfire@gmail.com>
 SPDX-FileCopyrightText: 2023 Nate Graham <nate@kde.org>

 SPDX-License-Identifier: GPL-2.0-or-later
 */

import QtQuick
import QtQuick.Effects
import QtQuick.Layouts
import org.kde.plasma.core as PlasmaCore
import org.kde.plasma.components as PlasmaComponents3
import org.kde.kwin as KWin
import org.kde.kirigami as Kirigami

KWin.TabBoxSwitcher {
    id: tabBox

    Instantiator {
        active: tabBox.visible
        delegate: PlasmaCore.Dialog {
            location: PlasmaCore.Types.Floating
            visible: true
            flags: Qt.ToolTip | Qt.X11BypassWindowManagerHint
            x: tabBox.screenGeometry.x + tabBox.screenGeometry.width * 0.5 - dialogMainItem.width * 0.5
            y: tabBox.screenGeometry.y + tabBox.screenGeometry.height * 0.5 - dialogMainItem.height * 0.5

            mainItem: FocusScope {
                id: dialogMainItem

                focus: true

                readonly property color accent: Kirigami.Theme.highlightColor
                readonly property int pad: Kirigami.Units.smallSpacing * 2

                property int maxWidth: tabBox.screenGeometry.width * 0.9
                property int maxHeight: tabBox.screenGeometry.height * 0.7
                property real screenFactor: tabBox.screenGeometry.width / tabBox.screenGeometry.height
                property int maxGridColumnsByWidth: Math.max(1, Math.floor(maxWidth / grid.cellWidth))

                // Balanced grid: as many columns as fit, without leaving a nearly empty last row
                property int gridColumns: {
                    const n = Math.max(1, grid.count);
                    const maxC = Math.min(n, maxGridColumnsByWidth);
                    const rows = Math.ceil(n / maxC);
                    return Math.ceil(n / rows);
                }
                property int gridRows: Math.ceil(Math.max(1, grid.count) / gridColumns)

                width: Math.min(grid.cellWidth * gridColumns, maxWidth) + pad * 2
                height: Math.min(grid.cellHeight * gridRows, maxHeight) + pad * 2

                clip: true

                GridView {
                    id: grid
                    anchors.fill: parent
                    anchors.margins: dialogMainItem.pad
                    focus: true
                    model: tabBox.model
                    currentIndex: tabBox.currentIndex

                    readonly property int spacing: Kirigami.Units.smallSpacing * 2
                    readonly property int headerHeight: Kirigami.Units.iconSizes.smallMedium + Kirigami.Units.smallSpacing * 2
                    readonly property int thumbnailWidth: Kirigami.Units.gridUnit * 14
                    readonly property int thumbnailHeight: Math.round(thumbnailWidth / dialogMainItem.screenFactor)
                    cellWidth: thumbnailWidth + spacing * 3
                    cellHeight: headerHeight + thumbnailHeight + spacing * 4

                    keyNavigationWraps: true
                    highlightMoveDuration: 0
                    highlight: Item {}

                    delegate: MouseArea {
                        id: item
                        width: grid.cellWidth
                        height: grid.cellHeight
                        focus: GridView.isCurrentItem
                        hoverEnabled: true

                        readonly property bool current: GridView.isCurrentItem

                        Accessible.name: model.caption
                        Accessible.role: Accessible.ListItem

                        onClicked: tabBox.model.activate(index)

                        Rectangle {
                            id: card
                            anchors.fill: parent
                            anchors.margins: grid.spacing / 2
                            radius: Kirigami.Units.cornerRadius * 2
                            color: {
                                const a = dialogMainItem.accent;
                                const t = Kirigami.Theme.textColor;
                                if (item.current) return Qt.rgba(a.r, a.g, a.b, 0.20);
                                if (item.containsMouse) return Qt.rgba(t.r, t.g, t.b, 0.07);
                                return Qt.rgba(t.r, t.g, t.b, 0.03);
                            }
                            border.width: item.current ? 2 : 1
                            border.color: {
                                const a = dialogMainItem.accent;
                                const t = Kirigami.Theme.textColor;
                                return item.current ? a : Qt.rgba(t.r, t.g, t.b, 0.08);
                            }
                            Behavior on color { ColorAnimation { duration: Kirigami.Units.shortDuration } }
                        }

                        ColumnLayout {
                            anchors.fill: card
                            anchors.margins: grid.spacing
                            spacing: grid.spacing

                            RowLayout {
                                Layout.fillWidth: true
                                Layout.preferredHeight: grid.headerHeight
                                spacing: Kirigami.Units.smallSpacing * 2

                                Kirigami.Icon {
                                    Layout.preferredWidth: Kirigami.Units.iconSizes.smallMedium
                                    Layout.preferredHeight: Kirigami.Units.iconSizes.smallMedium
                                    source: model.icon
                                }

                                PlasmaComponents3.Label {
                                    Layout.fillWidth: true
                                    text: model.caption
                                    textFormat: Text.PlainText
                                    elide: Text.ElideRight
                                    font.weight: item.current ? Font.DemiBold : Font.Normal
                                }

                                PlasmaComponents3.ToolButton {
                                    id: closeButton
                                    Layout.preferredWidth: grid.headerHeight
                                    Layout.preferredHeight: grid.headerHeight
                                    icon.name: "window-close-symbolic"
                                    visible: model.closeable && typeof tabBox.model.close !== 'undefined'
                                        && (item.containsMouse || closeButton.hovered || item.current
                                            || Kirigami.Settings.tabletMode || Kirigami.Settings.hasTransientTouchInput)
                                    onClicked: tabBox.model.close(index)
                                }
                            }

                            // Thumbnail with rounded corners
                            Item {
                                id: thumbBox
                                Layout.fillWidth: true
                                Layout.fillHeight: true

                                Item {
                                    id: thumbSource
                                    anchors.fill: parent
                                    visible: false
                                    layer.enabled: true
                                    KWin.WindowThumbnail {
                                        anchors.fill: parent
                                        wId: windowId
                                    }
                                }
                                Rectangle {
                                    id: thumbMask
                                    anchors.fill: parent
                                    radius: Kirigami.Units.cornerRadius
                                    visible: false
                                    layer.enabled: true
                                }
                                MultiEffect {
                                    anchors.fill: parent
                                    source: thumbSource
                                    maskEnabled: true
                                    maskSource: thumbMask
                                    maskThresholdMin: 0.5
                                    maskSpreadAtMin: 1.0
                                }
                            }
                        }
                    }

                    onCurrentIndexChanged: tabBox.currentIndex = grid.currentIndex
                }

                Kirigami.PlaceholderMessage {
                    anchors.centerIn: parent
                    width: parent.width - Kirigami.Units.largeSpacing * 2
                    icon.source: "edit-none"
                    text: i18ndc("kwin", "@info:placeholder no entries in the task switcher", "No open windows")
                    visible: grid.count === 0
                }

                Keys.onPressed: event => {
                    if (event.key === Qt.Key_Left) {
                        grid.moveCurrentIndexLeft();
                    } else if (event.key === Qt.Key_Right) {
                        grid.moveCurrentIndexRight();
                    } else if (event.key === Qt.Key_Up) {
                        grid.moveCurrentIndexUp();
                    } else if (event.key === Qt.Key_Down) {
                        grid.moveCurrentIndexDown();
                    } else {
                        return;
                    }
                    grid.currentIndexChanged(grid.currentIndex);
                }
            }

            onSceneGraphError: () => {
                // Intentionally empty, otherwise QtQuick may qFatal() on a graphics reset.
            }
        }
    }
}
