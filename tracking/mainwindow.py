import sys
import cv2
import asyncio
# import threading
import websockets
import json




from PyQt6.QtGui import QAction,QIcon,QCursor
from PyQt6.QtWidgets import ( QApplication, QMainWindow, QWidget,
    QVBoxLayout, QFileDialog, QToolBar,QStackedWidget, QMessageBox, QTabWidget, 
    QScrollArea)

from PyQt6.QtCore import  Qt, QEvent, QTranslator, QCoreApplication

# from qasync import QEventLoop, asyncSlot


from tracking import Tracking
from canvas import CanvasWidget, CameraWidget
from participants import VirtualParticipant,Line,Polygon,Activity
from options_widgets import ParticipantsWidget

# client_name = ""
# clients = {}
# Network TODO
class NetUpdateEvent(QEvent):
    def __init__(self, text):
        super().__init__(QEvent.Type(QEvent.registerEventType()))
        self.text = text

# 
class MainWindow(QMainWindow):
    """
    Main GUI Class

     Parameters:
        working_view (str):
        edit_mode (str):
        language (str):
        visible_connections (bool):
        visible_image (bool):
        visible_rects (bool):
    """
    def __init__(self, working_view='camera',edit_mode='move',
                 language='el',visible_connections=True,
                 visible_image=True,visible_rects=True):
        super().__init__()
        
        self.tracking = Tracking(self)
        self.setWindowTitle('strobe')
        self.activity = None
        #self.canvas_width = 600
        #self.canvas_height = 480
        self.translator = QTranslator()
        if language=='el':
            self.translator.load("translations/el.qm")
        else:
            self.translator.load("translations/en.qm")
        QCoreApplication.installTranslator(self.translator)

        self.settings = {
            'working_view': working_view, # Working view 'camera', 'edit'
            'edit_mode': edit_mode, # Edit mode 'move', 'participant'
            'visible_image': visible_image, # True, False
            'visible_connections': visible_connections, # True, False
            'visible_rects': visible_rects, # True, False
            'language': language, # 'el', 'en'
        }
        
        # Set up UI
        self.setup_ui()

    def setup_ui(self):
        """
        Setups Gui
        """
        # Video display label and edit label
        self.canvases = [CameraWidget(self),CanvasWidget(self)]
        self.stack_widget = QStackedWidget()
        
        for canvas in self.canvases:
            #canvas.setFixedSize(self.canvas_width, self.canvas_height)
            canvas.setScaledContents(True)
            self.stack_widget.addWidget(canvas)
        content_layout = QVBoxLayout()
        content_layout.addWidget(self.stack_widget, alignment=Qt.AlignmentFlag.AlignHCenter | Qt.AlignmentFlag.AlignVCenter)

        content_widget = QWidget()
        content_widget.setLayout(content_layout)

        # Scroll area που τυλίγει το κεντρικό περιεχόμενο
        self.scroll_area = QScrollArea()
        self.scroll_area.setWidgetResizable(True)
        self.scroll_area.setWidget(content_widget)
        # Layouts
        self.main_layout = QVBoxLayout()
        self.main_layout.addWidget(self.scroll_area)

        if self.settings['working_view'] == "edit":
            self.stack_widget.setCurrentIndex(1)  # shows canvas
        else:
            self.stack_widget.setCurrentIndex(0)  # shows video

        self.central_widget = QWidget()
        self.central_widget.setLayout(self.main_layout)
        self.setCentralWidget(self.central_widget)

        # Tabs στο κάτω μέρος
        self.options_panel = QTabWidget()
        self.options_panel.setTabPosition(QTabWidget.TabPosition.North)
        self.participants_widget = ParticipantsWidget(self)
        self.options_panel.addTab(self.participants_widget, self.tr("Participants"))
        self.main_layout.addWidget(self.options_panel)
        self.options_panel.setVisible(True) 
        
        self.init_actions()
        self.init_tool_bar()
        self.init_menu_bar()

        
        self.showMaximized()
    
    def init_actions(self):
        """
        Init actions and shortcuts
        """
        # ----- File Menu Actions -----
        self.open_video_action = QAction(self.tr("Video"), self)
        self.exit_action = QAction(self.tr("Exit"), self)
        self.exit_action.setShortcut("Ctrl+X")
        self.exit_action.triggered.connect(self.close)
        self.addAction(self.exit_action)
        
         # ----- Edit Menu Actions -----
        self.edit_move_action = QAction(self.tr("Move"), self, checkable=True)
        self.edit_move_action.setShortcut("Ctrl+M")
        self.edit_move_action.triggered.connect(lambda: self.action_edit_mode('move'))
        self.addAction(self.edit_move_action)
        self.edit_participants_action = QAction(self.tr("Edit Participant"), self, checkable=True)
        self.edit_participants_action.setShortcut("Ctrl+P")
        self.edit_participants_action.triggered.connect(lambda: self.action_edit_mode('participant'))
        self.addAction(self.edit_participants_action)
        if self.settings['edit_mode']=='move':
            self.edit_move_action.setChecked(True)
        elif self.settings['edit_mode']=='participant':
            self.edit_participants_action.setChecked(True)
        self.edit_actions = {'move': self.edit_move_action, 'participant': self.edit_participants_action}

        # ----- View Menu Actions-----
        
        if self.settings['visible_image']:
            self.toggle_show_image = QAction(self.tr("Show Image"), self, checkable=True)
            self.toggle_show_image.setChecked(True)
        else:
            self.toggle_show_image = QAction(self.tr("Hide Image"), self, checkable=True)
            self.toggle_show_image.setChecked(True)
        self.toggle_show_image.triggered.connect(self.action_toggle_show_image)
        self.toggle_show_image.setShortcut("Ctrl+I")
        self.addAction(self.toggle_show_image)
        
        
        self.toggle_lines_action = QAction(self.tr("Connections"), self, checkable=True)
        self.toggle_lines_action.setShortcut("Ctrl+L")
        if self.settings['visible_connections']:
            self.toggle_lines_action.setChecked(True)
        self.toggle_lines_action.triggered.connect(self.action_toggle_lines)
        self.addAction(self.toggle_lines_action)
        
        self.toggle_rectangles_action = QAction(self.tr("Rectangles"), self, checkable=True)
        self.toggle_rectangles_action.setShortcut("Ctrl+R")
        if self.settings['visible_rects']:
            self.toggle_rectangles_action.setChecked(True)
        self.toggle_rectangles_action.triggered.connect(self.action_toggle_rects)
        self.addAction(self.toggle_rectangles_action)

        self.camera_view_action = QAction(self.tr("Camera Window"), self, checkable=True)
        self.camera_view_action.setShortcut("Ctrl+C")
        self.camera_view_action.triggered.connect(lambda: self.action_set_view('camera'))
        self.edit_view_action = QAction(self.tr("Edit Window"), self, checkable=True)
        self.edit_view_action.triggered.connect(lambda: self.action_set_view('edit'))
        self.edit_view_action.setShortcut("Ctrl+E")
        if self.settings['working_view']=='camera':
            self.camera_view_action.setChecked(True)
        elif self.settings['working_view']=='edit':
            self.edit_view_action.setChecked(True)
        self.view_actions = {'camera': self.camera_view_action, 'edit': self.edit_view_action}
        
        self.fullscreen_action = QAction(self.tr("Full Screen"), self)
        self.fullscreen_action.setShortcut("F11")
        self.fullscreen_action.triggered.connect(self.action_toggle_fullscreen)
        self.addAction(self.fullscreen_action)

        self.panel_options_action = QAction("Options", self, checkable=True)
        self.panel_options_action.triggered.connect(self.action_toggle_options_panel)
        self.panel_options_action.setChecked(True)

        # ----- Activities -----
        self.open_activity_action = QAction(self.tr("Open"), self)
        self.open_activity_action.setShortcut("Ctrl+A")
        self.open_activity_action.triggered.connect(self.action_open_activity)
        self.addAction(self.open_activity_action)


        # ----- Help Menu Actions -----
        self.help_action = QAction(self.tr("Help"), self)
        self.help_action.setShortcut("F1")
        self.help_action.triggered.connect(self.show_help)

        

        self.el_action = QAction("Ελληνικά", self)
        self.en_action = QAction("English", self)

        self.el_action.triggered.connect(lambda: self.action_change_language("el"))
        self.en_action.triggered.connect(lambda: self.action_change_language("en"))
        


        self.about_action = QAction(self.tr("About"), self)
        self.about_action.triggered.connect(self.show_about)
        self.shortcut_info = [
            (self.open_activity_action, "Open Activity"),
            (self.exit_action, "Exit"),
            (self.edit_move_action, "Move"),
            (self.edit_participants_action, "Edit Participants"),
            (self.toggle_show_image, "Show Image"),
            (self.toggle_lines_action, "Connections"),
            (self.toggle_rectangles_action, "Rectangles"),
            (self.camera_view_action, "Camera Window"),
            (self.edit_view_action, "Edit Window"),
            (self.fullscreen_action, "Full Screen"),
            (self.help_action, "Help"),
        ]
    
    def init_tool_bar(self):
        """
        Main toolbar of the main window
        """
        self.toolbar = QToolBar(self.tr("Βασική Γραμμή Εργαλείων"))
        self.toolbar.setStyleSheet("""
                QToolBar {
                    background-color: #f0f0f0;      /* Χρώμα φόντου */
                    spacing: 10px;                  /* Απόσταση μεταξύ κουμπιών */
                    padding: 5px;
                }
                QToolButton {
                    background-color: #e0e0e0;
                    border: none;
                    padding: 5px;
                }
                QToolButton:hover {
                    background-color: #d0d0d0;
                }
            """)
        
        if self.settings['visible_image']:
            self.video_button = QAction(QIcon("icons/video.svg"),self.tr("Show Image"), self, checkable=True)
            self.video_button.setChecked(True)
            self.video_button.setToolTip(self.tr("Hide Image"))
        else:
            self.video_button = QAction(QIcon("icons/video.svg"),self.tr("Hide Image"), self, checkable=True)
            self.video_button.setChecked(False)
            self.video_button.setToolTip(self.tr("Show Image"))
        self.video_button.triggered.connect(self.action_toggle_show_image)
        self.toolbar.addAction(self.video_button)

        #self.name_button = QAction(QIcon("icons/user.svg"),"Αλλαγή ονόματος", self)
        #self.name_button.setToolTip("Κάνε κλικ για να αλλάξεις το όνομα συμμετέχοντα")
        #self.toolbar.addAction(self.name_button)

        #view_menu.addAction(self.fullscreen_action)
        self.addToolBar(self.toolbar)
    # Main menu bar
    def init_menu_bar(self):
        menu_bar = self.menuBar()

        # ----- File Menu -----
        self.file_menu = menu_bar.addMenu(self.tr("File"))
        self.open_file_menu = self.file_menu.addMenu(self.tr("Open"))
        self.open_file_menu.addAction(self.open_video_action)
        self.file_menu.addSeparator()
        self.file_menu.addAction(self.exit_action)
        
        # ----- Edit Menu -----
        self.edit_menu = menu_bar.addMenu(self.tr("Edit"))
        self.edit_menu.addAction(self.edit_move_action)
        self.edit_menu.addAction(self.edit_participants_action)
        
        # ----- View Menu -----
        self.view_menu = menu_bar.addMenu(self.tr("View"))
        self.view_menu.addAction(self.toggle_lines_action)
        self.view_menu.addAction(self.toggle_rectangles_action)
        self.view_menu.addAction(self.toggle_show_image)
        self.view_menu.addSeparator()
        self.view_menu.addAction(self.camera_view_action)
        self.view_menu.addAction(self.edit_view_action)
        self.view_menu.addSeparator()
        self.view_menu.addAction(self.fullscreen_action)
        self.view_menu.addSeparator()
        self.view_menu.addAction(self.panel_options_action)
        # ----- Activities Menu -----
        self.activities_menu = menu_bar.addMenu(self.tr("Activities"))
        self.activities_menu.addAction(self.open_activity_action)

        # ----- Help Menu -----
        self.help_menu = menu_bar.addMenu(self.tr("Help"))
        self.help_menu.addAction(self.el_action)
        self.help_menu.addAction(self.en_action)
        self.help_menu.addAction(self.help_action)
        self.help_menu.addAction(self.about_action)
    def update_language(self):
        self.file_menu.setTitle(self.tr("File"))
        self.open_file_menu.setTitle(self.tr("Open"))
        self.exit_action.setText(self.tr("Exit"))
        self.edit_menu.setTitle(self.tr("Edit"))
        self.edit_move_action.setText(self.tr("Move"))
        self.edit_participants_action.setText(self.tr("Edit Participant"))
        self.view_menu.setTitle(self.tr("View"))
        if self.settings['visible_image']:
            self.toggle_show_image.setText(self.tr("Show Image"))
        else:
            self.toggle_show_image.setText(self.tr("Hide Image"))
        self.toggle_lines_action.setText(self.tr("Connections"))
        self.toggle_rectangles_action.setText(self.tr("Rectangles"))
        self.fullscreen_action.setText(self.tr("Full Screen"))
        self.panel_options_action.setText(self.tr("Options"))
        self.camera_view_action.setText(self.tr("Camera Window"))
        self.edit_view_action.setText(self.tr("Edit Window"))
        self.activities_menu.setTitle(self.tr("Activities"))
        self.open_activity_action.setText(self.tr("Open Activity"))
        
        self.help_menu.setTitle(self.tr("Help"))
        self.help_action.setText(self.tr("Help"))
        if self.settings['visible_image']:
            self.video_button.setToolTip(self.tr("Hide Image"))
        else:
            self.video_button.setToolTip(self.tr("Show Image"))
    
    def refresh(self,full=False):
        self.participants_widget.refresh(full)

    #### Gui Actions ####
    def action_open_activity(self):
        file_path, _ = QFileDialog.getOpenFileName(self, 'Open file', '.', "Activity Files (*.json)")
        if file_path:
            with open(file_path, "r", encoding="utf-8") as f:
                data = json.load(f)

                # Δημιουργία σημείων
                points = {}
                for pid, pinfo in data["points"].items():
                    points[pid] = VirtualParticipant(
                        x=pinfo["x"],
                        y=pinfo["y"],
                        id=pid,
                        color=pinfo.get("color", "black"),
                        size=pinfo.get("size", 2)
                    )

                # Δημιουργία σχημάτων
                shapes = []
                for item in data["shapes"]:
                    if item["type"] == "point":
                        shapes.append(points[item["ref"]])

                    elif item["type"] == "line":
                        p1, p2 = [points[pid] for pid in item["points"]]
                        shapes.append(Line(
                            p1, p2,
                            color=item.get("color", "black"),
                            width=item.get("width", 2)
                        ))

                    elif item["type"] == "polygon":
                        poly_points = [points[pid] for pid in item["points"]]
                        shapes.append(Polygon(
                            poly_points,
                            color=item.get("color", "black"),
                            width=item.get("width", 2)
                        ))
                self.activity = Activity(shapes)

    def action_toggle_lines(self):
        self.settings['visible_connections'] = not self.settings['visible_connections']
    def action_toggle_rects(self):
        self.settings['visible_rects'] = not self.settings['visible_rects']
    
    def action_toggle_fullscreen(self):
        if self.isFullScreen():
            self.menuBar().show()
            self.toolbar.show()
            self.setWindowFlags(Qt.WindowType.FramelessWindowHint)
            self.showFullScreen()
        else:
            self.menuBar().hide()
            self.toolbar.hide()
            self.setWindowFlags(Qt.WindowType.Window)
            self.showNormal()
    
    def action_edit_mode(self,mode):
        self.settings['edit_mode']=mode
        for key, action in self.edit_actions.items():
            action.setChecked(key == mode)
        if mode=='move':
            self.setCursor(QCursor(Qt.CursorShape.ArrowCursor ))
        elif mode=='participant':
            self.setCursor(QCursor(Qt.CursorShape.PointingHandCursor))

    
    def action_set_view(self, mode):
        self.settings['working_view'] = mode
        for key, action in self.view_actions.items():
            action.setChecked(key == mode)
        if mode == "edit":
            self.stack_widget.setCurrentIndex(1)  # shows canvas
        else:
            self.stack_widget.setCurrentIndex(0)  # shows video
        self.update()
    
    def action_toggle_options_panel(self, checked):
        if checked:
            self.options_panel.setVisible(True)
        else:
            self.options_panel.setVisible(False)
    def action_toggle_show_image(self):
        self.settings['visible_image'] = not self.settings['visible_image']

        if self.settings['visible_image']:
            self.video_button.setChecked(True)
            self.video_button.setToolTip(self.tr("Hide Image"))
            self.toggle_show_image.setText(self.tr("Hide Image"))
        else:
            self.video_button.setChecked(False)
            self.video_button.setToolTip(self.tr("Show Image"))
            self.toggle_show_image.setText(self.tr("Show Image"))
    def action_change_language(self, lang_code):
        if lang_code == "el":
            self.translator.load("translations/el.qm")
        elif lang_code == "en":
            self.translator.load("translations/en.qm")

        QCoreApplication.installTranslator(self.translator)
        self.update_language()
    
    def show_about(self):
        QMessageBox.information(self, "About", "Αυτή είναι μια εφαρμογή ανίχνευσης συμμετεχόντων.\nandpapas, akontog © 2025")
    
    def show_help(self):
        help_text = "<h3>" + self.tr("Keyboard Shortcuts") + "</h3><ul>"
        for action, desc in self.shortcut_info:
            shortcut = action.shortcut().toString()
            if shortcut:
                help_text += f"<li><b>{self.tr(desc)}:</b> {shortcut}</li>"
        help_text += "</ul>"

        QMessageBox.information(self, self.tr("Help"), help_text)
      
    

       
        
        
       
    async def connect(self, name):
        self.client_name = name
        self.websocket = await websockets.connect("ws://localhost:8765")
        self.connected = True
        client_info = {"name": self.client_name, "position": {"x": self.pos.x(), "y": self.pos.y()}}
        print("Sending " + str(client_info))
        await self.websocket.send(json.dumps({
            "id": 1,
            "operant": client_info
        }))
        asyncio.create_task(self.listen())

    async def listen(self):
        try:
            async for message in self.websocket:
                print(message)
                self.clients = json.loads(message)
                
                print(f"Painting {len(self.clients)} clients...")
                self.update()
        except websockets.ConnectionClosed:
            print("Connection closed.")

    def send_position(self):
        if self.websocket:
            client_info = {"name": self.client_name, "position": {"x": self.pos.x(), "y": self.pos.y()}}
            asyncio.create_task(self.websocket.send(json.dumps({
                "id": 2,
                "operant": client_info
            })))

def main():
    # TODO sys.argv <- θέλουμε command line args; αλλιώς app = QApplication([])
    app = QApplication(sys.argv)
    # loop = QEventLoop(app)
    # asyncio.set_event_loop(loop)
    window = MainWindow()
    # hidden by default
    window.show()
    # event loop (app.exec())
    sys.exit(app.exec())

if __name__ == "__main__":
    main()
