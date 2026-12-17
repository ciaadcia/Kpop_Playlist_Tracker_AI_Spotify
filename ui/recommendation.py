from PyQt5.QtWidgets import *
from PyQt5.QtCore import Qt
from PyQt5.QtCore import Qt, QSize
from PyQt5.QtGui import QPixmap
from ml.recommender import recommend_tracks
from spotify.auth import get_access_token, get_current_user, clear_session
from spotify.api import (create_playlist,add_tracks_to_playlist)

class RecommendationPage(QWidget):
    def __init__(self, access_token=None):
        super().__init__()
        self.access_token = access_token
        self.profile = None
        self.tracks = []
        self.setup_ui()
        if access_token:
            self.load_profile()

    def setup_ui(self):
        self.setStyleSheet("""
            QWidget {
                background-color: #0D0B14;
                color: #F5F7FA;
                font-family: "Segoe UI";
            }
            QLabel { background: transparent; }
            QFrame#sidebar { background: #05070A; border-radius: 12px; }
            QFrame#content { background: #12161D; border-radius: 12px; }
            QFrame#topbar { background: transparent; }
            QLabel#brand { color: #8DCEFF; font-size: 17px; font-weight: 800; }
            QLabel#title { color: #FFFFFF; font-size: 28px; font-weight: 800; }
            QLabel#subtitle { color: #A7B0BC; font-size: 12px; }
            QLabel#sectionTitle { color: #FFFFFF; font-size: 18px; font-weight: 700; }
            QLabel#label { color: #AFA7BC; font-size: 12px; font-weight: 600; }
            QFrame#card { background-color: #17131F; border: 1px solid #292333; border-radius: 14px; }
            QFrame#accountSidebar { background-color: #09080D; border-right: 1px solid #26212E; }
            QLabel#accountHint { color: #A7A0AE; font-size: 12px; }
            QLabel#accountName { color: #FFFFFF; font-size: 14px; font-weight: 700; }
            QPushButton#accountAction { background: #8DCEFF; border-radius: 8px; color: #10151B; padding: 10px; }
            QPushButton#logoutAction { background: transparent; border: 1px solid #494351; border-radius: 8px; color: #E4DDEB; padding: 9px; }
            QComboBox, QSpinBox {
                background-color: #211B2B; border: 1px solid #352C42; border-radius: 8px;
                padding: 10px; color: white; font-size: 13px;
            }
            QComboBox:hover, QSpinBox:hover { border-color: #74BFFF; }
            QPushButton { background: #8DCEFF; border: none; border-radius: 10px; padding: 13px; color: #10151B; font-size: 13px; font-weight: 700; }
            QPushButton:hover { background: #A9DAFF; }
            QPushButton:disabled { background: #3A3442; color: #77717F; }
            QListWidget { background: transparent; border: none; outline: none; }
            QListWidget::item { background: transparent; border: none; padding: 6px; margin: 3px 0; }
            QCheckBox { color: #F5F7FA; font-size: 13px; spacing: 12px; padding: 6px; background: transparent; }
            QCheckBox::indicator { width: 17px; height: 17px; }
            QLabel#prediction { background: transparent; border: none; padding: 8px 0; color: #A9DAFF; font-size: 13px; }
        """)
        app_layout = QHBoxLayout(self)
        app_layout.setContentsMargins(0, 0, 0, 0)
        app_layout.setSpacing(0)
        sidebar = QFrame()
        sidebar.setObjectName("accountSidebar")
        sidebar.setFixedWidth(205)
        sidebar_layout = QVBoxLayout(sidebar)
        sidebar_layout.setContentsMargins(16, 24, 16, 18)
        sidebar_layout.setSpacing(12)
        brand = QLabel("♫  K-POP FINDER")
        brand.setStyleSheet("color:#8DCEFF;font-size:15px;font-weight:800;background:transparent")
        sidebar_layout.addWidget(brand)
        sidebar_layout.addSpacing(22)
        connection_title = QLabel("SPOTIFY ACCOUNT")
        connection_title.setObjectName("label")
        sidebar_layout.addWidget(connection_title)
        self.avatar = QLabel("♫")
        self.avatar.setAlignment(Qt.AlignCenter)
        self.avatar.setFixedSize(58, 58)
        self.avatar.setStyleSheet("background:#211B2B;color:#8DCEFF;border-radius:29px;font-size:24px")
        sidebar_layout.addWidget(self.avatar, alignment=Qt.AlignLeft)
        self.account_name = QLabel("Not connected")
        self.account_name.setObjectName("accountName")
        self.account_name.setWordWrap(True)
        sidebar_layout.addWidget(self.account_name)
        self.account_status = QLabel("Connect Spotify to create playlists in your account.")
        self.account_status.setObjectName("accountHint")
        self.account_status.setWordWrap(True)
        sidebar_layout.addWidget(self.account_status)
        self.connect_button = QPushButton("CONNECT ACCOUNT")
        self.connect_button.setObjectName("accountAction")
        self.connect_button.clicked.connect(self.connect_account)
        sidebar_layout.addWidget(self.connect_button)
        self.logout_button = QPushButton("LOG OUT")
        self.logout_button.setObjectName("logoutAction")
        self.logout_button.clicked.connect(self.logout)
        self.logout_button.hide()
        sidebar_layout.addWidget(self.logout_button)
        sidebar_layout.addStretch()
        sidebar_note = QLabel("Account details come from your Spotify profile.")
        sidebar_note.setObjectName("accountHint")
        sidebar_note.setWordWrap(True)
        sidebar_layout.addWidget(sidebar_note)
        app_layout.addWidget(sidebar)

        content = QWidget()
        main_layout = QVBoxLayout()
        main_layout.setContentsMargins(35, 30, 35, 30)
        main_layout.setSpacing(18)
        title = QLabel("Create your K-Pop Playlist")
        title.setObjectName("title")
        subtitle = QLabel("Tell us your mood, activity, and time.")
        subtitle.setObjectName("subtitle")
        main_layout.addWidget(title)
        main_layout.addWidget(subtitle)

        input_card = QFrame()
        input_card.setObjectName("card")

        input_layout = QVBoxLayout()
        input_layout.setContentsMargins(20, 20, 20, 20)
        input_layout.setSpacing(15)

        section_title = QLabel("Your preferences")
        section_title.setObjectName("sectionTitle")

        input_layout.addWidget(section_title)

        selectors = QHBoxLayout()
        selectors.setSpacing(12)

        mood_layout = QVBoxLayout()

        mood_label = QLabel("MOOD")
        mood_label.setObjectName("label")

        self.mood = QComboBox()
        self.mood.addItems([
            "Happy",
            "Sad",
            "Calm",
            "Energetic",
            "Romantic"
        ])

        mood_layout.addWidget(mood_label)
        mood_layout.addWidget(self.mood)

        activity_layout = QVBoxLayout()

        activity_label = QLabel("ACTIVITY")
        activity_label.setObjectName("label")

        self.activity = QComboBox()
        self.activity.addItems([
            "Workout",
            "Study",
            "Relax",
            "Party"
        ])

        activity_layout.addWidget(activity_label)
        activity_layout.addWidget(self.activity)

        time_layout = QVBoxLayout()

        time_label = QLabel("TIME")
        time_label.setObjectName("label")

        self.time = QComboBox()
        self.time.addItems([
            "Morning",
            "Afternoon",
            "Evening",
            "Night"
        ])

        time_layout.addWidget(time_label)
        time_layout.addWidget(self.time)

        songs_layout = QVBoxLayout()

        songs_label = QLabel("SONGS")
        songs_label.setObjectName("label")

        self.song_count = QSpinBox()
        self.song_count.setMinimum(5)
        self.song_count.setMaximum(20)
        self.song_count.setValue(10)

        songs_layout.addWidget(songs_label)
        songs_layout.addWidget(self.song_count)

        selectors.addLayout(mood_layout)
        selectors.addLayout(activity_layout)
        selectors.addLayout(time_layout)
        selectors.addLayout(songs_layout)

        input_layout.addLayout(selectors)

        self.recommend_button = QPushButton(
            "FIND MY MUSIC"
        )

        self.recommend_button.clicked.connect(
            self.recommend
        )

        input_layout.addWidget(
            self.recommend_button
        )

        input_card.setLayout(input_layout)

        main_layout.addWidget(input_card)

        self.prediction = QLabel(
            "Your mix is ready when you are. Choose a mood to get started."
        )

        self.prediction.setObjectName(
            "prediction"
        )

        self.prediction.setWordWrap(True)

        main_layout.addWidget(self.prediction)

        result_header = QHBoxLayout()

        result_title = QLabel(
            "Recommended tracks"
        )

        result_title.setObjectName(
            "sectionTitle"
        )

        self.selected_label = QLabel(
            "0 selected"
        )

        self.selected_label.setObjectName(
            "subtitle"
        )

        result_header.addWidget(
            result_title
        )

        result_header.addStretch()

        result_header.addWidget(
            self.selected_label
        )

        main_layout.addLayout(result_header)

        self.results = QListWidget()

        main_layout.addWidget(self.results)

        self.create_playlist_button = QPushButton(
            "CREATE SPOTIFY PLAYLIST"
        )

        self.create_playlist_button.setEnabled(
            False
        )

        self.create_playlist_button.clicked.connect(
            self.create_playlist
        )

        main_layout.addWidget(self.create_playlist_button)
        content.setLayout(main_layout)
        app_layout.addWidget(content, 1)
        self.recommend_button.setEnabled(bool(self.access_token))
        self.create_playlist_button.setEnabled(False)

    def load_profile(self):
        try:
            self.profile = get_current_user(self.access_token)
            display_name = self.profile.get("display_name") or self.profile.get("id") or "Spotify user"
            self.account_name.setText(display_name)
            self.account_status.setText("Connected to Spotify")
            self.connect_button.hide()
            self.logout_button.show()
            images = self.profile.get("images") or []
            if images and images[0].get("url"):
                import requests
                response = requests.get(images[0]["url"], timeout=8)
                response.raise_for_status()
                pixmap = QPixmap()
                pixmap.loadFromData(response.content)
                if not pixmap.isNull():
                    self.avatar.setPixmap(pixmap.scaled(58, 58, Qt.KeepAspectRatioByExpanding, Qt.SmoothTransformation))
                    self.avatar.setText("")
        except Exception as error:
            self.account_name.setText("Spotify connected")
            self.account_status.setText(f"Could not load profile: {error}")
            self.connect_button.setText("RECONNECT")
            self.connect_button.show()
            self.logout_button.show()

    def connect_account(self):
        self.connect_button.setEnabled(False)
        self.connect_button.setText("CONNECTING...")
        QApplication.setOverrideCursor(Qt.WaitCursor)
        try:
            token_data = get_access_token(force_login=True)
            self.access_token = token_data["access_token"]
            self.recommend_button.setEnabled(True)
            self.load_profile()
        except Exception as error:
            QMessageBox.critical(self, "Spotify Connection Error", str(error))
            self.connect_button.setText("CONNECT ACCOUNT")
            self.connect_button.show()
        finally:
            self.connect_button.setEnabled(True)
            QApplication.restoreOverrideCursor()

    def logout(self):
        clear_session()
        import webbrowser
        webbrowser.open("https://accounts.spotify.com/logout")
        self.access_token = None
        self.profile = None
        self.tracks = []
        self.results.clear()
        self.selected_label.setText("0 selected")
        self.recommend_button.setEnabled(False)
        self.create_playlist_button.setEnabled(False)
        self.account_name.setText("Not connected")
        self.account_status.setText("Signed out. Connect again to use another Spotify account.")
        self.avatar.setPixmap(QPixmap())
        self.avatar.setText("♫")
        self.connect_button.setText("CONNECT ACCOUNT")
        self.connect_button.show()
        self.logout_button.hide()

    def recommend(self):
        mood = self.mood.currentText()
        activity = self.activity.currentText()
        time = self.time.currentText()

        try:
            category, tracks = recommend_tracks(
                self.access_token,
                mood,
                activity,
                time,
                limit=20
            )

        except Exception as error:
            QMessageBox.critical(
                self,
                "Recommendation Error",
                str(error)
            )

            return

        self.tracks = tracks

        self.prediction.setText(
            f"Predicted K-Pop style: {category}"
        )

        self.results.clear()

        self.create_playlist_button.setEnabled(
            False
        )

        for track in tracks:
            artists = ", ".join(
                artist["name"]
                for artist in track["artists"]
            )

            album = track["album"]["name"]

            text = (
                f"{track['name']}\n"
                f"{artists} • {album}"
            )

            item = QListWidgetItem()

            checkbox = QCheckBox(text)

            checkbox.stateChanged.connect(
                self.update_selection
            )

            item.setSizeHint(QSize(0, 65))

            self.results.addItem(
                item
            )

            self.results.setItemWidget(
                item,
                checkbox
            )

        self.update_selection()

    def update_selection(self):
        selected = 0

        for index in range(
            self.results.count()
        ):
            item = self.results.item(
                index
            )

            checkbox = self.results.itemWidget(
                item
            )

            if checkbox.isChecked():
                selected += 1

        self.selected_label.setText(
            f"{selected} selected"
        )

        self.create_playlist_button.setEnabled(
            5 <= selected <= 20
        )

    def create_playlist(self):
        selected_tracks = []

        for index in range(
            self.results.count()
        ):
            item = self.results.item(
                index
            )

            checkbox = self.results.itemWidget(
                item
            )

            if checkbox.isChecked():
                selected_tracks.append(
                    self.tracks[index]
                )

        if len(selected_tracks) < 5:
            QMessageBox.warning(
                self,
                "Not Enough Songs",
                "Please select at least 5 songs."
            )

            return

        if len(selected_tracks) > 20:
            QMessageBox.warning(
                self,
                "Too Many Songs",
                "You can select a maximum of 20 songs."
            )

            return

        playlist_name, ok = QInputDialog.getText(
            self,
            "Create Spotify Playlist",
            "Playlist name:"
        )

        if not ok:
            return

        playlist_name = playlist_name.strip()

        if not playlist_name:
            return

        mood = self.mood.currentText()
        activity = self.activity.currentText()
        time = self.time.currentText()

        description = (
            f"K-Pop playlist generated by "
            f"K-Pop Finder. "
            f"Mood: {mood} | "
            f"Activity: {activity} | "
            f"Time: {time}"
        )

        try:
            profile = get_current_user(
                self.access_token
            )

            user_id = profile["id"]

            playlist = create_playlist(
                self.access_token,
                user_id,
                playlist_name,
                description,
                public=False
            )

            playlist_id = playlist["id"]

            track_ids = [
                track["id"]
                for track in selected_tracks
            ]

            add_tracks_to_playlist(
                self.access_token,
                playlist_id,
                track_ids
            )

            playlist_url = playlist[
                "external_urls"
            ]["spotify"]

            QMessageBox.information(
                self,
                "Playlist Created!",
                f"Your playlist has been created successfully!\n\n"
                f"{playlist_name}\n"
                f"{len(selected_tracks)} songs added."
            )

            import webbrowser

            webbrowser.open(
                playlist_url
            )

        except Exception as error:
            QMessageBox.critical(
                self,
                "Spotify Error",
                str(error)
            )

