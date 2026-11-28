# יצירת חלון הגרפים עם PySide6 ו-Matplotlib
from matplotlib.backends.backend_qtagg import (
    FigureCanvasQTAgg,
    NavigationToolbar2QT,
)
from matplotlib.figure import Figure
from PySide6.QtCore import QSize, Qt, QTimer
from PySide6.QtGui import QColor, QFont
from PySide6.QtWidgets import (
    QApplication,
    QComboBox,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QSizePolicy,
    QStyle,
    QTabWidget,
    QTableWidget,
    QTableWidgetItem,
    QToolButton,
    QVBoxLayout,
    QWidget,
)

from Export import ExportWindow

class GraphWindow(QWidget):
    # אתחול חלון הגרפים
    def __init__(self, main_window=None):
        super().__init__()
        self.main_window = main_window
        self.export_window = ExportWindow(self.main_window, self)

        # מעקב אחר העקומות המוצגות כעת בכל לשונית
        self.body1_displayed = False
        self.body2_displayed = False
        self.rate_displayed_simulations = []
        self.cumulative_displayed_simulations = []

        # רשימות צבעים וסגנונות קו אחידים לפי מספר הסימולציה
        self.simulation_colors = [
            "#0D9488",
            "#7C3AED",
            "#EA580C",
            "#2871B8",
            "#DC2626",
            "#64748B",
        ]
        self.simulation_linestyles = ["-", "--", "-.", ":"]

        # מעקב חד-פעמי לבדיקת גיאומטריית המסגרת לאחר הצגת החלון
        self._pending_post_show_fit = False
        self._pending_fit_screen = None

        # מקדם קנה מידה מקומי לחלון הגרפים (מחושב תמיד מערכי הבסיס המקוריים)
        self.base_ui_scale = 0.80
        self.ui_scale = self.base_ui_scale

        self.setupUI()

    # המרת מידה מקורית בפיקסלים לפי מקדם קנה המידה הנוכחי (מניעת הקטנה כפולה)
    def _si(self, base_value, minimum=1):
        return max(minimum, int(round(base_value * self.ui_scale)))

    # המרת גודל גופן מקורי בפיקסלים/נקודות תוך שמירה על סף קריאות
    def _sf(self, base_value, minimum=8):
        return max(minimum, int(round(base_value * self.ui_scale)))

    def _sm(self, base_value, minimum=7.5):
        return max(minimum, round(base_value * self.ui_scale, 1))

    # חישוב מקדם קנה מידה מתאים לשטח המסך הזמין (בסיס 0.80 עם התאמה עדינה למסכים קטנים)
    def compute_ui_scale(self, available):
        if available is None:
            return self.base_ui_scale
        height_scale = (available.height() / 750.0) * self.base_ui_scale
        width_scale = (available.width() / 1150.0) * self.base_ui_scale
        scale = min(self.base_ui_scale, height_scale, width_scale)
        return max(0.68, min(self.base_ui_scale, round(scale, 2)))

    # החלת גיליון עיצוב מקומי מדורג לחלון הגרפים בלבד מתוך ערכי הבסיס המקוריים
    def apply_scaled_stylesheet(self):
        s = self.ui_scale
        r_card = self._si(10, 5)
        r_header = self._si(8, 4)
        r_ctrl = self._si(6, 4)
        r_btn = self._si(4, 3)

        f_header_title = self._sf(20, 13)
        f_header_sub = self._sf(11, 8)
        f_section = self._sf(15, 10)
        f_secondary = self._sf(12, 9)
        f_combo = self._sf(13, 9)
        f_draw = self._sf(14, 10)
        f_btn_sec = self._sf(13, 9)
        f_toggle = self._sf(12, 9)
        f_table = self._sf(12, 9)
        f_tab = self._sf(13, 9)
        f_toolbar_lbl = self._sf(11, 8)
        f_eq_heading = self._sf(13, 9)
        f_eq_sub = self._sf(11, 8)
        f_eq_exp = self._sf(11, 8)

        tb_btn_box = self._si(18, 12)
        tb_btn_pad = max(1, int(round(2 * s)))
        tb_pad_v = max(1, int(round(1 * s)))
        tb_pad_h = self._si(4, 2)
        tb_spacing = self._si(3, 2)
        tb_sep_mv = self._si(4, 2)
        tb_sep_mh = self._si(2, 1)

        tab_pad_v = self._si(8, 4)
        tab_pad_h = self._si(18, 10)
        tab_mr = self._si(4, 2)
        tab_sel_b = max(2, int(round(3 * s)))

        combo_pad_v = max(1, int(round(2 * s)))
        combo_pad_h = self._si(10, 6)
        toggle_pad_v = self._si(4, 2)
        toggle_pad_h = self._si(12, 7)
        hdr_pad_v = self._si(4, 2)
        hdr_pad_h = self._si(8, 4)
        cat_bar = max(3, int(round(4 * s)))

        self.setStyleSheet(
            f"""
            #graphHeaderCard {{
                border-radius: {r_header}px;
            }}
            #graphWindow QLabel#headerTitle {{
                font-size: {f_header_title}px;
            }}
            #graphWindow QLabel#headerSubtitle {{
                font-size: {f_header_sub}px;
            }}
            #graphPlotCard,
            #graphControlsCard,
            #graphTableCard {{
                border-radius: {r_card}px;
            }}
            #graphWindow QLabel#sectionTitle,
            #graphWindow QLabel#cardTitle {{
                font-size: {f_section}px;
            }}
            #graphWindow QLabel#secondaryLabel {{
                font-size: {f_secondary}px;
            }}
            #graphWindow QComboBox {{
                border-radius: {r_ctrl}px;
                padding: {combo_pad_v}px {combo_pad_h}px;
                font-size: {f_combo}px;
            }}
            #graphWindow QPushButton#drawButton {{
                border-radius: {r_ctrl}px;
                font-size: {f_draw}px;
            }}
            #graphWindow QPushButton#graphSecondaryButton {{
                border-radius: {r_ctrl}px;
                font-size: {f_btn_sec}px;
            }}
            #graphWindow QPushButton#toggleTableButton {{
                border-radius: {r_ctrl}px;
                padding: {toggle_pad_v}px {toggle_pad_h}px;
                font-size: {f_toggle}px;
            }}
            #graphWindow QTableWidget#parametersTable {{
                border-radius: {r_ctrl}px;
                font-size: {f_table}px;
            }}
            #graphWindow QHeaderView::section {{
                padding: {hdr_pad_v}px {hdr_pad_h}px;
                font-size: {f_table}px;
            }}
            #graphWindow QLabel#categoryGeneral {{
                font-size: {f_table}px;
                border-left: {cat_bar}px solid #64748B;
            }}
            #graphWindow QLabel#categoryBody1 {{
                font-size: {f_table}px;
                border-left: {cat_bar}px solid #DC2626;
            }}
            #graphWindow QLabel#categoryBody2 {{
                font-size: {f_table}px;
                border-left: {cat_bar}px solid #2871B8;
            }}
            #graphWindow QLabel#tableSeparatorParam,
            #graphWindow QLabel#tableSeparatorValue,
            #graphWindow QLabel#tableSeparatorValueVariable {{
                font-size: {f_table}px;
            }}
            #graphWindow QToolBar#graphToolbar {{
                border-radius: {r_ctrl}px;
                spacing: {tb_spacing}px;
                padding: {tb_pad_v}px {tb_pad_h}px;
            }}
            #graphWindow QToolBar#graphToolbar::separator {{
                margin: {tb_sep_mv}px {tb_sep_mh}px;
            }}
            #graphWindow QToolBar#graphToolbar QToolButton {{
                border-radius: {r_btn}px;
                padding: {tb_btn_pad}px;
                min-width: {tb_btn_box}px;
                max-width: {tb_btn_box}px;
                min-height: {tb_btn_box}px;
                max-height: {tb_btn_box}px;
            }}
            #graphWindow QToolBar#graphToolbar QLabel {{
                font-size: {f_toolbar_lbl}px;
                padding: 0px {self._si(6, 3)}px 0px 0px;
            }}
            #graphWindow QTabWidget#graphTabs::pane {{
                border-top-right-radius: {r_card}px;
                border-bottom-left-radius: {r_card}px;
                border-bottom-right-radius: {r_card}px;
            }}
            #graphWindow QTabWidget#graphTabs QTabBar::tab {{
                border-top-left-radius: {r_header}px;
                border-top-right-radius: {r_header}px;
                padding: {tab_pad_v}px {tab_pad_h}px;
                margin-right: {tab_mr}px;
                font-size: {f_tab}px;
            }}
            #graphWindow QTabWidget#graphTabs QTabBar::tab:selected {{
                border-bottom: {tab_sel_b}px solid #2871B8;
            }}
            #graphWindow QWidget#graphTabPage {{
                border-radius: {r_header}px;
            }}
            #graphWindow QLabel#equationHeading {{
                font-size: {f_eq_heading}px;
            }}
            #graphWindow QLabel#equationSubheading {{
                font-size: {f_eq_sub}px;
            }}
            #graphWindow QWidget#equationCard {{
                border-radius: {r_header}px;
            }}
            #graphWindow QLabel#equationExplanation {{
                font-size: {f_eq_exp}px;
            }}
            """
        )

    # עדכון מידות כל הרכיבים, הפריסות, הטבלה, הסרגלים והגרפים לפי מקדם קנה מידה מערכי הבסיס
    def apply_ui_scale(self, scale):
        self.ui_scale = scale

        # 1. גיליון עיצוב מקומי לחלון הגרפים בלבד
        self.apply_scaled_stylesheet()

        # 2. כרטיס כותרת עליון
        self.header_text_layout.setSpacing(self._si(2, 1))
        self.header_layout.setContentsMargins(
            self._si(16), self._si(8), self._si(16), self._si(8)
        )

        # 3. פריסות לשוניות הגרפים וקנבסים
        tab_mh = self._si(10)
        tab_mv = self._si(6)
        tab_sp = self._si(4)
        canvas_min_w = self._si(260, 180)
        canvas_min_h = self._si(120, 84)
        for layout, canvas in (
            (self.temperature_tab_layout, self.canvas),
            (self.rate_tab_layout, self.rate_canvas),
            (self.cumulative_tab_layout, self.cumulative_canvas),
        ):
            layout.setContentsMargins(tab_mh, tab_mv, tab_mh, tab_mv)
            layout.setSpacing(tab_sp)
            canvas.setMinimumSize(canvas_min_w, canvas_min_h)

        # 4. סרגלי הניווט של Matplotlib
        self.style_toolbar(self.toolbar)
        self.style_toolbar(self.rate_toolbar)
        self.style_toolbar(self.cumulative_toolbar)

        # 5. כרטיס הבקרה (ללא QScrollArea — פריסה ישירה וסימטרית)
        ctrl_w = self._si(214, 150)
        ctrl_mh = self._si(14, 8)
        ctrl_mv = self._si(8, 5)
        ctrl_sp = self._si(5, 3)
        self.controls_card.setFixedWidth(ctrl_w + 2 * ctrl_mh + 2)
        self.controls_layout.setContentsMargins(ctrl_mh, ctrl_mv, ctrl_mh, ctrl_mv)
        self.controls_layout.setSpacing(ctrl_sp)

        self.controls_title.setFixedHeight(self._si(24, 16))
        lbl_h = self._si(17, 13)
        combo_h = self._si(28, 20)
        btn_h = self._si(32, 23)
        self.simulation_select_label.setFixedSize(ctrl_w, lbl_h)
        self.simulation_selector.setFixedSize(ctrl_w, combo_h)
        self.body_select_label.setFixedSize(ctrl_w, lbl_h)
        self.body_selector.setFixedSize(ctrl_w, combo_h)
        self.draw_button.setFixedSize(ctrl_w, btn_h)
        self.clear_button.setFixedSize(ctrl_w, btn_h)
        self.export_button.setFixedSize(ctrl_w, btn_h)

        # 6. אזור המשוואה השולטת
        eq_canvas_w = self._si(190, 132)
        self.equation_heading.setFixedHeight(self._si(20, 14))
        self.equation_card.setFixedWidth(ctrl_w)
        self.equation_canvas1.setFixedWidth(eq_canvas_w)
        self.equation_canvas2.setFixedWidth(eq_canvas_w)
        self.equation_card_layout.setContentsMargins(
            self._si(10, 6), self._si(6, 4), self._si(10, 6), self._si(6, 4)
        )
        self.equation_card_layout.setSpacing(self._si(3, 2))
        self.equation_section_layout.setContentsMargins(0, self._si(4, 2), 0, 0)
        self.equation_section_layout.setSpacing(self._si(4, 2))
        self.update_equation_display(self.graph_tabs.currentIndex())

        # 7. מכל עליון ופריסה ראשית
        self.top_content_layout.setSpacing(self._si(14, 8))
        self.main_layout.setContentsMargins(
            self._si(12, 8), self._si(10, 6), self._si(12, 8), self._si(10, 6)
        )
        self.main_layout.setSpacing(self._si(8, 5))

        # 8. כרטיס טבלת הפרמטרים
        self.toggle_table_button.setFixedHeight(self._si(26, 19))
        self.table_header_layout.setSpacing(self._si(12, 8))
        self.table_card_layout.setContentsMargins(
            self._si(14, 8), self._si(8, 5), self._si(14, 8), self._si(8, 5)
        )
        self.table_card_layout.setSpacing(self._si(6, 4))

        self.table_row_height = self._si(22, 16)
        self.table_header_height = self._si(28, 20)
        self.parameters_table.verticalHeader().setMinimumSectionSize(
            self.table_row_height
        )
        self.parameters_table.verticalHeader().setDefaultSectionSize(
            self.table_row_height
        )
        for row in range(self.parameters_table.rowCount()):
            self.parameters_table.setRowHeight(row, self.table_row_height)
        self.parameters_table.horizontalHeader().setFixedHeight(
            self.table_header_height
        )
        self.parameters_table.setMinimumHeight(self._si(90, 60))
        self.parameters_table.setColumnWidth(0, self._si(105, 72))
        self.parameters_table.setColumnWidth(1, self._si(275, 190))
        sim_col_w = self._si(135, 96)
        for col in range(2, self.parameters_table.columnCount()):
            self.parameters_table.setColumnWidth(col, sim_col_w)

        # 9. עדכון גופני Matplotlib בגרפים הקיימים
        self.refresh_axes_typography()

        if self.parameters_table.isVisible():
            self.update_expanded_table_height()

    # עדכון גדלי הגופנים של הצירים, הכותרות והמקרא בכל שלושת הגרפים לפי קנה המידה
    def refresh_axes_typography(self):
        title_fs = self._sm(13, 9.0)
        title_pad = self._sm(12, 6.0)
        label_fs = self._sm(11, 8.0)
        tick_fs = self._sm(10, 7.5)
        legend_fs = self._sm(10, 7.5)

        for ax, canvas in (
            (self.ax, self.canvas),
            (self.rate_ax, self.rate_canvas),
            (self.cumulative_ax, self.cumulative_canvas),
        ):
            current_title = ax.get_title()
            if current_title:
                ax.set_title(
                    current_title,
                    color="#23364D",
                    fontsize=title_fs,
                    fontweight="bold",
                    pad=title_pad,
                )
            ax.xaxis.label.set_fontsize(label_fs)
            ax.yaxis.label.set_fontsize(label_fs)
            ax.tick_params(colors="#64748B", labelsize=tick_fs)
            legend = ax.get_legend()
            if legend is not None:
                for text in legend.get_texts():
                    text.set_fontsize(legend_fs)
            canvas.draw_idle()

    # בניית ממשק המשתמש
    def setupUI(self):
        self.setObjectName("graphWindow")
        self.setWindowTitle("Heat Transfer Graphs")

        # יצירת כרטיס הכותרת העליון
        self.header_card = QWidget()
        self.header_card.setObjectName("graphHeaderCard")

        self.header_title = QLabel("Heat Transfer Graphs")
        self.header_title.setObjectName("headerTitle")

        self.header_subtitle = QLabel("Simulation Results & Comparison")
        self.header_subtitle.setObjectName("headerSubtitle")

        self.header_text_layout = QVBoxLayout()
        self.header_text_layout.setContentsMargins(0, 0, 0, 0)
        self.header_text_layout.setSpacing(2)
        self.header_text_layout.addWidget(self.header_title)
        self.header_text_layout.addWidget(self.header_subtitle)

        self.header_layout = QHBoxLayout()
        self.header_layout.setContentsMargins(16, 8, 16, 8)
        self.header_layout.addLayout(self.header_text_layout)
        self.header_layout.addStretch()
        self.header_card.setLayout(self.header_layout)

        # יצירת אזור הלשוניות לשלושת הגרפים בצד שמאל
        self.graph_tabs = QTabWidget()
        self.graph_tabs.setObjectName("graphTabs")

        # לשונית 1: גרף טמפרטורה מול זמן
        self.temperature_tab = QWidget()
        self.temperature_tab.setObjectName("graphTabPage")

        self.figure = Figure(figsize=(8, 3.3), layout="constrained")
        self.canvas = FigureCanvasQTAgg(self.figure)
        self.canvas.setSizePolicy(
            QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding
        )
        self.ax = self.figure.add_subplot(111)
        self.style_axes("Temperature vs. Time")

        self.toolbar = NavigationToolbar2QT(self.canvas, self)

        self.temperature_tab_layout = QVBoxLayout()
        self.temperature_tab_layout.addWidget(self.canvas, 1)
        self.temperature_tab_layout.addWidget(self.toolbar)
        self.temperature_tab.setLayout(self.temperature_tab_layout)

        # לשונית 2: גרף קצב מעבר חום מול זמן
        self.rate_tab = QWidget()
        self.rate_tab.setObjectName("graphTabPage")

        self.rate_figure = Figure(figsize=(8, 3.3), layout="constrained")
        self.rate_canvas = FigureCanvasQTAgg(self.rate_figure)
        self.rate_canvas.setSizePolicy(
            QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding
        )
        self.rate_ax = self.rate_figure.add_subplot(111)
        self.style_axes(
            "Heat Transfer Rate vs. Time",
            self.rate_ax,
            self.rate_figure,
            "Heat Transfer Rate (W)",
        )

        self.rate_toolbar = NavigationToolbar2QT(self.rate_canvas, self)

        self.rate_tab_layout = QVBoxLayout()
        self.rate_tab_layout.addWidget(self.rate_canvas, 1)
        self.rate_tab_layout.addWidget(self.rate_toolbar)
        self.rate_tab.setLayout(self.rate_tab_layout)

        # לשונית 3: גרף מעבר חום מצטבר מול זמן
        self.cumulative_tab = QWidget()
        self.cumulative_tab.setObjectName("graphTabPage")

        self.cumulative_figure = Figure(figsize=(8, 3.3), layout="constrained")
        self.cumulative_canvas = FigureCanvasQTAgg(self.cumulative_figure)
        self.cumulative_canvas.setSizePolicy(
            QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding
        )
        self.cumulative_ax = self.cumulative_figure.add_subplot(111)
        self.style_axes(
            "Cumulative Heat Transfer vs. Time",
            self.cumulative_ax,
            self.cumulative_figure,
            "Transferred Energy (kJ)",
        )

        self.cumulative_toolbar = NavigationToolbar2QT(
            self.cumulative_canvas, self
        )

        self.cumulative_tab_layout = QVBoxLayout()
        self.cumulative_tab_layout.addWidget(self.cumulative_canvas, 1)
        self.cumulative_tab_layout.addWidget(self.cumulative_toolbar)
        self.cumulative_tab.setLayout(self.cumulative_tab_layout)

        # הוספת שלוש הלשוניות הקבועות וקביעת ברירת המחדל
        self.graph_tabs.addTab(self.temperature_tab, "Temperature")
        self.graph_tabs.addTab(self.rate_tab, "Heat Transfer Rate")
        self.graph_tabs.addTab(self.cumulative_tab, "Cumulative Heat Transfer")
        self.graph_tabs.setCurrentIndex(0)

        # יצירת כרטיס הבקרה בצד ימין בפריסה ישירה ללא מנגנון גלילה
        self.controls_card = QWidget()
        self.controls_card.setObjectName("graphControlsCard")
        self.controls_card.setSizePolicy(
            QSizePolicy.Policy.Fixed, QSizePolicy.Policy.Expanding
        )

        self.controls_title = QLabel("Graph Controls")
        self.controls_title.setObjectName("cardTitle")
        self.controls_title.setAlignment(Qt.AlignmentFlag.AlignCenter)

        controls_divider = QWidget()
        controls_divider.setObjectName("dividerLine")
        controls_divider.setFixedHeight(1)

        # יצירת רשימה לבחירת הסימולציה
        self.simulation_select_label = QLabel("Select Simulation")
        self.simulation_select_label.setObjectName("secondaryLabel")

        self.simulation_selector = QComboBox()
        self.simulation_selector.currentIndexChanged.connect(
            self.simulation_changed
        )

        # יצירת רשימה לבחירת הגוף
        self.body_select_label = QLabel("Select Body")
        self.body_select_label.setObjectName("secondaryLabel")

        self.body_selector = QComboBox()
        self.body_selector.addItems(["Body 1", "Body 2"])
        self.body_selector.setCurrentText("Body 1")

        # חיבור שינוי לשונית לעדכון זמינות בחירת הגוף
        self.graph_tabs.currentChanged.connect(self.tab_changed)

        # יצירת כפתור שרטוט
        self.draw_button = QPushButton("Draw")
        self.draw_button.setObjectName("drawButton")
        self.draw_button.setEnabled(False)
        self.draw_button.clicked.connect(self.draw_graph)

        # יצירת כפתור ניקוי
        self.clear_button = QPushButton("Clear")
        self.clear_button.setObjectName("graphSecondaryButton")
        self.clear_button.clicked.connect(self.clear_graph)

        # יצירת כפתור ייצוא נתונים
        self.export_button = QPushButton("Export Data")
        self.export_button.setObjectName("graphSecondaryButton")
        self.export_button.clicked.connect(self.open_export_window)

        # יצירת אזור המשוואה השולטת כיחידה עצמאית שניתן להסתיר במצב טבלה מורחבת
        self.equation_section = QWidget()
        equation_divider = QWidget()
        equation_divider.setObjectName("dividerLine")
        equation_divider.setFixedHeight(1)

        self.equation_heading = QLabel("Governing Equation")
        self.equation_heading.setObjectName("equationHeading")
        self.equation_heading.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self.equation_card = QWidget()
        self.equation_card.setObjectName("equationCard")

        self.equation_subheading1 = QLabel()
        self.equation_subheading1.setObjectName("equationSubheading")
        self.equation_subheading1.setAlignment(Qt.AlignmentFlag.AlignCenter)

        # קנבס Matplotlib ייעודי להצגת המשוואה הראשונה באיכות גבוהה
        self.equation_figure1 = Figure()
        self.equation_canvas1 = FigureCanvasQTAgg(self.equation_figure1)
        self.equation_ax1 = self.equation_figure1.add_subplot(111)

        self.equation_mid_divider = QWidget()
        self.equation_mid_divider.setObjectName("dividerLine")
        self.equation_mid_divider.setFixedHeight(1)

        self.equation_subheading2 = QLabel()
        self.equation_subheading2.setObjectName("equationSubheading")
        self.equation_subheading2.setAlignment(Qt.AlignmentFlag.AlignCenter)

        # קנבס Matplotlib ייעודי להצגת המשוואה השנייה במידת הצורך
        self.equation_figure2 = Figure()
        self.equation_canvas2 = FigureCanvasQTAgg(self.equation_figure2)
        self.equation_ax2 = self.equation_figure2.add_subplot(111)

        equation_inner_divider = QWidget()
        equation_inner_divider.setObjectName("dividerLine")
        equation_inner_divider.setFixedHeight(1)

        self.equation_explanation_label = QLabel()
        self.equation_explanation_label.setObjectName("equationExplanation")
        self.equation_explanation_label.setAlignment(
            Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter
        )
        self.equation_explanation_label.setWordWrap(True)

        self.equation_card_layout = QVBoxLayout()
        self.equation_card_layout.addWidget(self.equation_subheading1)
        self.equation_card_layout.addWidget(self.equation_canvas1)
        self.equation_card_layout.addWidget(self.equation_mid_divider)
        self.equation_card_layout.addWidget(self.equation_subheading2)
        self.equation_card_layout.addWidget(self.equation_canvas2)
        self.equation_card_layout.addWidget(equation_inner_divider)
        self.equation_card_layout.addWidget(self.equation_explanation_label)
        self.equation_card.setLayout(self.equation_card_layout)

        self.equation_section_layout = QVBoxLayout()
        self.equation_section_layout.addWidget(equation_divider)
        self.equation_section_layout.addWidget(self.equation_heading)
        self.equation_section_layout.addWidget(self.equation_card)
        self.equation_section.setLayout(self.equation_section_layout)

        # סידור רכיבי הבקרה ישירות בתוך כרטיס הבקרה ללא גלילה
        self.controls_layout = QVBoxLayout()
        self.controls_layout.addWidget(self.controls_title)
        self.controls_layout.addWidget(controls_divider)
        self.controls_layout.addWidget(self.simulation_select_label)
        self.controls_layout.addWidget(self.simulation_selector)
        self.controls_layout.addWidget(self.body_select_label)
        self.controls_layout.addWidget(self.body_selector)
        self.controls_layout.addWidget(self.draw_button)
        self.controls_layout.addWidget(self.clear_button)
        self.controls_layout.addWidget(self.export_button)
        self.controls_layout.addWidget(self.equation_section)
        self.controls_layout.addStretch()
        self.controls_card.setLayout(self.controls_layout)

        # סידור אזור הגרפים והבקרה במכל העליון הגמיש
        self.top_container = QWidget()
        self.top_container.setSizePolicy(
            QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding
        )
        self.top_content_layout = QHBoxLayout()
        self.top_content_layout.setContentsMargins(0, 0, 0, 0)
        self.top_content_layout.addWidget(self.graph_tabs, 1)
        self.top_content_layout.addWidget(self.controls_card)
        self.top_container.setLayout(self.top_content_layout)

        # יצירת כרטיס טבלת פרמטרי הסימולציה
        self.table_card = QWidget()
        self.table_card.setObjectName("graphTableCard")

        self.parameters_title = QLabel("Simulation Parameters")
        self.parameters_title.setObjectName("sectionTitle")

        self.simulations_count_label = QLabel("0 completed simulations")
        self.simulations_count_label.setObjectName("secondaryLabel")

        # יצירת כפתור להצגה והסתרה של טבלת הפרמטרים
        self.toggle_table_button = QPushButton("Show Simulation Parameters ▼")
        self.toggle_table_button.setObjectName("toggleTableButton")
        self.toggle_table_button.clicked.connect(self.toggle_parameters_table)

        self.table_header_layout = QHBoxLayout()
        self.table_header_layout.addWidget(self.parameters_title)
        self.table_header_layout.addWidget(self.simulations_count_label)
        self.table_header_layout.addStretch()
        self.table_header_layout.addWidget(self.toggle_table_button)

        self.table_divider = QWidget()
        self.table_divider.setObjectName("dividerLine")
        self.table_divider.setFixedHeight(1)
        self.table_divider.setVisible(False)

        # הגדרת טבלת הפרמטרים בגובה מחושב לכל 12 השורות עם גלילה אופקית להשוואות
        self.table_row_height = 22
        self.table_header_height = 28
        self.parameters_table = QTableWidget(12, 2)
        self.parameters_table.setObjectName("parametersTable")
        self.parameters_table.setHorizontalHeaderLabels(["Category", "Parameter"])
        self.parameters_table.setAlternatingRowColors(True)
        self.parameters_table.verticalHeader().setVisible(False)
        self.parameters_table.setSizePolicy(
            QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding
        )
        self.parameters_table.setVerticalScrollBarPolicy(
            Qt.ScrollBarPolicy.ScrollBarAsNeeded
        )
        self.parameters_table.setHorizontalScrollBarPolicy(
            Qt.ScrollBarPolicy.ScrollBarAsNeeded
        )
        self.parameters_table.setEditTriggers(
            QTableWidget.EditTrigger.NoEditTriggers
        )
        self.parameters_table.setVisible(False)

        # הגדרת קטגוריות מעוצבות ומיזוג תאים אנכי בעמודת הקטגוריה
        general_label = QLabel("General")
        general_label.setObjectName("categoryGeneral")
        general_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.parameters_table.setSpan(0, 0, 2, 1)
        self.parameters_table.setCellWidget(0, 0, general_label)

        body1_label = QLabel("Body 1")
        body1_label.setObjectName("categoryBody1")
        body1_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.parameters_table.setSpan(2, 0, 5, 1)
        self.parameters_table.setCellWidget(2, 0, body1_label)

        body2_label = QLabel("Body 2")
        body2_label.setObjectName("categoryBody2")
        body2_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.parameters_table.setSpan(7, 0, 5, 1)
        self.parameters_table.setCellWidget(7, 0, body2_label)

        # מילוי שמות הפרמטרים בעמודה השנייה והוספת קו הפרדה בין הקבוצות
        parameter_names = [
            "Thermal Conductance (W/°C)",
            "Simulation Duration (s)",
            "Material",
            "Initial Temperature (°C)",
            "Mass (kg)",
            "Specific Heat Capacity (J/(kg·°C))",
            "Heating Power (W)",
            "Material",
            "Initial Temperature (°C)",
            "Mass (kg)",
            "Specific Heat Capacity (J/(kg·°C))",
            "Heating Power (W)",
        ]
        for row in range(len(parameter_names)):
            if row == 1 or row == 6:
                param_label = QLabel(parameter_names[row])
                param_label.setObjectName("tableSeparatorParam")
                param_label.setAlignment(
                    Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter
                )
                self.parameters_table.setCellWidget(row, 1, param_label)
            else:
                self.parameters_table.setItem(
                    row, 1, QTableWidgetItem(parameter_names[row])
                )

        self.table_card_layout = QVBoxLayout()
        self.table_card_layout.addLayout(self.table_header_layout)
        self.table_card_layout.addWidget(self.table_divider)
        self.table_card_layout.addWidget(self.parameters_table, 1)
        self.table_card.setLayout(self.table_card_layout)
        self.table_card.setSizePolicy(
            QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Maximum
        )

        # סידור כל הכרטיסים בחלון הראשי של הגרפים במרווחים קומפקטיים
        self.main_layout = QVBoxLayout()
        self.main_layout.addWidget(self.header_card, 0)
        self.main_layout.addWidget(self.top_container, 1)
        self.main_layout.addWidget(self.table_card, 0)
        self.setLayout(self.main_layout)

        # החלת קנה המידה האחיד והתאמת גודל ומיקום החלון לשטח המסך הזמין
        self.apply_ui_scale(self.base_ui_scale)
        self.fit_to_screen()

    # איתור המסך הפעיל המכיל את החלון הראשי (או את חלון הגרפים בהפעלה ישירה)
    def get_target_screen(self):
        if self.main_window is not None:
            if self.main_window.isVisible():
                screen = QApplication.screenAt(
                    self.main_window.frameGeometry().center()
                )
                if screen is not None:
                    return screen
            window_handle = self.main_window.windowHandle()
            if window_handle is not None and window_handle.screen() is not None:
                return window_handle.screen()
            screen = self.main_window.screen()
            if screen is not None:
                return screen

        if self.isVisible():
            screen = QApplication.screenAt(self.frameGeometry().center())
            if screen is not None:
                return screen

        window_handle = self.windowHandle()
        if window_handle is not None and window_handle.screen() is not None:
            return window_handle.screen()

        screen = self.screen()
        if screen is not None:
            return screen

        return QApplication.primaryScreen()

    # מדידת שולי המסגרת ושורת הכותרת של החלון (או הערכה שמרנית לפני הצגת החלון)
    def get_frame_margins(self):
        if self.isVisible():
            frame_geom = self.frameGeometry()
            client_geom = self.geometry()
            frame_w = max(0, frame_geom.width() - client_geom.width())
            frame_h = max(0, frame_geom.height() - client_geom.height())
            if frame_w > 0 or frame_h > 0:
                return frame_w, frame_h

        title_h = self.style().pixelMetric(
            QStyle.PixelMetric.PM_TitleBarHeight, None, self
        )
        border_w = self.style().pixelMetric(
            QStyle.PixelMetric.PM_DefaultFrameWidth, None, self
        )
        frame_w = max(0, border_w * 2)
        frame_h = max(32, title_h + border_w)
        return frame_w, frame_h

    # התאמת גודל ומיקום החלון לשטח מסך זמין נתון תוך התחשבות בקנה המידה ובמסגרת
    def fit_to_available_geometry(self, available):
        desired_scale = self.compute_ui_scale(available)
        if abs(desired_scale - self.ui_scale) > 1e-6:
            self.apply_ui_scale(desired_scale)

        avail_w = max(1, available.width())
        avail_h = max(1, available.height())
        frame_w, frame_h = self.get_frame_margins()

        max_client_w = max(1, avail_w - frame_w)
        max_client_h = max(1, avail_h - frame_h)

        # הגדרת גודל מינימלי מותאם לקנה המידה מבלי לחרוג משטח המסך הזמין
        min_width = min(self._si(760, 520), max_client_w)
        min_height = min(self._si(560, 400), max_client_h)
        self.setMinimumSize(min_width, min_height)

        # יעדי גודל עליונים מותאמים לממשק המוקטן הכוללים מסגרת וכותרת
        target_outer_w = min(self._si(1250, 760), int(avail_w * 0.90))
        target_outer_h = min(self._si(800, 520), int(avail_h * 0.85))

        target_client_w = min(
            max_client_w, max(min_width, target_outer_w - frame_w)
        )
        target_client_h = min(
            max_client_h, max(min_height, target_outer_h - frame_h)
        )

        # כיבוד מינימום הפריסה בפועל מבלי לחרוג מהשטח הזמין
        layout_min = self.minimumSizeHint()
        if layout_min.isValid():
            target_client_w = min(
                max_client_w, max(target_client_w, layout_min.width())
            )
            target_client_h = min(
                max_client_h, max(target_client_h, layout_min.height())
            )

        self.resize(target_client_w, target_client_h)

        if self.parameters_table.isVisible():
            self.update_expanded_table_height()

        outer_w = target_client_w + frame_w
        outer_h = target_client_h + frame_h
        x = available.x() + max(0, (avail_w - outer_w) // 2)
        y = available.y() + max(0, (avail_h - outer_h) // 2)
        self.move(x, y)

    # חישוב גודל התחלתי מתאים למסך הפעיל ומרכוז החלון בתוך השטח הזמין
    def fit_to_screen(self, screen=None):
        target_screen = screen if screen is not None else self.get_target_screen()
        if target_screen is not None:
            if not self.isVisible() and (self.isMaximized() or self.isMinimized()):
                self.setWindowState(
                    self.windowState()
                    & ~Qt.WindowState.WindowMaximized
                    & ~Qt.WindowState.WindowMinimized
                )

            window_handle = self.windowHandle()
            if window_handle is not None:
                window_handle.setScreen(target_screen)

            self.fit_to_available_geometry(target_screen.availableGeometry())

            if not self.isVisible():
                self._pending_post_show_fit = True
                self._pending_fit_screen = target_screen
        else:
            self.setMinimumSize(700, 450)
            self.resize(1100, 648)

    # בדיקה והתאמה סופית חד-פעמית לאחר הצגת החלון ומדידת המסגרת האמיתית
    def _finalize_post_show_fit(self):
        if not self._pending_post_show_fit:
            return

        self._pending_post_show_fit = False
        target_screen = self._pending_fit_screen
        self._pending_fit_screen = None

        if not self.isVisible() or self.isMaximized() or self.isMinimized():
            return

        if target_screen is None:
            target_screen = self.get_target_screen()
        if target_screen is None:
            return

        self.fit_to_available_geometry(target_screen.availableGeometry())

    # הפעלת אימות הגיאומטריה הסופי פעם אחת בלבד לאחר פתיחת החלון
    def showEvent(self, event):
        super().showEvent(event)
        if self._pending_post_show_fit and not event.spontaneous():
            QTimer.singleShot(0, self._finalize_post_show_fit)

    # חישוב הגובה הנדרש להצגת כל 12 שורות הטבלה, הכותרת, המסגרת ופס הגלילה האופקי
    def calculate_required_table_height(self):
        total_rows_height = max(
            self.parameters_table.verticalHeader().length(),
            self.parameters_table.rowCount() * self.table_row_height,
        )
        frame_height = self.parameters_table.frameWidth() * 2 + 4

        # בדיקה האם נדרש פס גלילה אופקי לפי סכום רוחבי העמודות
        total_columns_width = 0
        for col in range(self.parameters_table.columnCount()):
            total_columns_width += self.parameters_table.columnWidth(col)

        available_table_width = max(100, self.width() - self._si(56, 36))
        hbar_height = 0
        if total_columns_width > available_table_width:
            hbar_height = (
                self.parameters_table.horizontalScrollBar().sizeHint().height()
            )

        return (
            self.table_header_height
            + total_rows_height
            + frame_height
            + hbar_height
        )

    # התאמת גובה כרטיס הטבלה המורחבת כך שכל 12 השורות יוצגו בגודל רגיל ללא הגדלת החלון
    def update_expanded_table_height(self):
        if not self.parameters_table.isVisible():
            return

        # רענון חישוב המינימום של החלק העליון לאחר הסתרת אזור המשוואה
        self.controls_layout.invalidate()
        self.controls_layout.activate()
        self.top_content_layout.invalidate()
        self.top_content_layout.activate()

        required_table_h = self.calculate_required_table_height()
        tc_margins = self.table_card_layout.contentsMargins()
        card_overhead = (
            tc_margins.top()
            + tc_margins.bottom()
            + self.table_card_layout.spacing() * 2
            + self.toggle_table_button.height()
            + self.table_divider.height()
            + 4
        )
        margins = self.main_layout.contentsMargins()
        layout_overhead = (
            margins.top() + margins.bottom() + self.main_layout.spacing() * 2
        )
        min_top_h = max(
            self._si(204, 140), self.top_container.minimumSizeHint().height()
        )
        header_h = max(self._si(52, 36), self.header_card.sizeHint().height())
        min_card_h = max(
            self._si(120, 84), self.table_card.minimumSizeHint().height()
        )
        available_for_table_card = max(
            min_card_h, self.height() - header_h - layout_overhead - min_top_h
        )
        target_card_h = min(
            required_table_h + card_overhead, available_for_table_card
        )
        self.table_card.setMaximumHeight(target_card_h)

    # שמירת פרופורציות הטבלה המורחבת בעת שינוי גודל החלון ידנית
    def resizeEvent(self, event):
        super().resizeEvent(event)
        if self.parameters_table.isVisible():
            self.update_expanded_table_height()

    # עיצוב קומפקטי ואחיד לסרגל הכלים של Matplotlib בכל לשוניות הגרפים
    def style_toolbar(self, toolbar):
        icon_px = self._si(16, 11)
        tb_h = self._si(29, 20)
        btn_px = self._si(24, 17)
        m_h = self._si(2, 1)
        m_v = max(1, int(round(1 * self.ui_scale)))
        sp = self._si(3, 2)

        toolbar.setObjectName("graphToolbar")
        toolbar.style().unpolish(toolbar)
        toolbar.style().polish(toolbar)
        toolbar.setIconSize(QSize(icon_px, icon_px))
        toolbar.setFixedHeight(tb_h)
        toolbar.setContentsMargins(m_h, m_v, m_h, m_v)
        if toolbar.layout() is not None:
            toolbar.layout().setContentsMargins(m_h, m_v, m_h, m_v)
            toolbar.layout().setSpacing(sp)
        for button in toolbar.findChildren(QToolButton):
            if button.objectName() != "qt_toolbar_ext_button":
                button.style().unpolish(button)
                button.style().polish(button)
                button.setIconSize(QSize(icon_px, icon_px))
                button.setFixedSize(btn_px, btn_px)

    # עיצוב אחיד לצירים, כותרות ורשת הגרף
    def style_axes(
        self, title, ax=None, figure=None, ylabel="Temperature (°C)"
    ):
        if ax is None:
            ax = self.ax
        if figure is None:
            figure = self.figure

        figure.set_facecolor("#FFFFFF")
        ax.set_facecolor("#FFFFFF")
        ax.set_title(
            title,
            color="#23364D",
            fontsize=self._sm(13, 9.0),
            fontweight="bold",
            pad=self._sm(12, 6.0),
        )
        ax.set_xlabel("Time (s)", color="#23364D", fontsize=self._sm(11, 8.0))
        ax.set_ylabel(ylabel, color="#23364D", fontsize=self._sm(11, 8.0))
        ax.grid(True, linestyle="--", color="#E2E8F0")
        ax.tick_params(colors="#64748B", labelsize=self._sm(10, 7.5))

        # עיצוב גבולות הצירים בגוון עדין
        ax.spines["top"].set_color("#E2E8F0")
        ax.spines["right"].set_color("#E2E8F0")
        ax.spines["left"].set_color("#CBD5E1")
        ax.spines["bottom"].set_color("#CBD5E1")

    # עדכון זמינות בחירת הגוף ותצוגת המשוואה בעת מעבר בין לשוניות הגרפים
    def tab_changed(self, index):
        self.body_selector.setEnabled(index == 0)
        self.update_equation_display(index)

    # הצגת נוסחה מתמטית ממורכזת באמצעות Matplotlib MathText
    def render_equation(self, ax, figure, canvas, latex_text, fontsize, height):
        scaled_height = self._si(height, 20)
        scaled_fontsize = self._sm(fontsize, 9.5)
        canvas.setFixedHeight(scaled_height)
        figure.set_facecolor("#F5F8FB")
        ax.clear()
        ax.set_facecolor("#F5F8FB")
        ax.axis("off")
        figure.subplots_adjust(left=0.0, right=1.0, top=1.0, bottom=0.0)
        ax.text(
            0.5,
            0.5,
            latex_text,
            ha="center",
            va="center",
            fontsize=scaled_fontsize,
            color="#23364D",
            math_fontfamily="cm",
            transform=ax.transAxes,
        )
        canvas.draw()

    # עדכון תצוגת המשוואה השולטת לפי הלשונית הפעילה
    def update_equation_display(self, index):
        p_gap = self._si(3, 1)
        p_gap_lg = self._si(4, 2)
        p_gap_sm = self._si(2, 1)

        if index == 0:
            self.equation_subheading1.setText("Temperature Change")
            self.equation_subheading1.setVisible(True)
            self.render_equation(
                self.equation_ax1,
                self.equation_figure1,
                self.equation_canvas1,
                r"$\Delta T = \frac{\Delta Q}{m \cdot c}$",
                17,
                52,
            )

            self.equation_mid_divider.setVisible(False)
            self.equation_subheading2.setVisible(False)
            self.equation_canvas2.setVisible(True)
            self.render_equation(
                self.equation_ax2,
                self.equation_figure2,
                self.equation_canvas2,
                r"$T_{\mathrm{new}} = T + \Delta T$",
                15,
                32,
            )

            explanation = (
                f"<p style='margin:0px 0px {p_gap}px 0px;'>"
                "<b style='color:#23364D;'>m</b> &mdash; Mass (kg)</p>"
                f"<p style='margin:0px 0px {p_gap}px 0px;'>"
                "<b style='color:#23364D;'>c</b> &mdash; Specific heat capacity "
                "(J/(kg&middot;&deg;C))</p>"
                "<p style='margin:0px;'>"
                "<b style='color:#23364D;'>&Delta;Q</b> &mdash; Net heat added (J)</p>"
            )
        elif index == 1:
            self.equation_subheading1.setText("Heat Transfer Rate")
            self.equation_subheading1.setVisible(True)
            self.render_equation(
                self.equation_ax1,
                self.equation_figure1,
                self.equation_canvas1,
                r"$\dot{Q}_{1\to2} = \sigma(T_1 - T_2)$",
                15,
                46,
            )

            self.equation_mid_divider.setVisible(False)
            self.equation_subheading2.setVisible(False)
            self.equation_canvas2.setVisible(False)

            explanation = (
                f"<p style='margin:0px 0px {p_gap}px 0px;'>"
                "<b style='color:#23364D;'>&sigma;</b> &mdash; Thermal conductance "
                "(W/&deg;C)</p>"
                f"<p style='margin:0px 0px {p_gap_lg}px 0px;'>"
                "<b style='color:#23364D;'>T<sub>1</sub>, T<sub>2</sub></b> "
                "&mdash; Temperature (&deg;C)</p>"
                f"<p style='margin:0px 0px {p_gap_sm}px 0px; color:#0D9488;'>"
                "Positive: Body 1 &rarr; Body 2</p>"
                "<p style='margin:0px;'>"
                "Negative: Body 2 &rarr; Body 1</p>"
            )
        else:
            self.equation_subheading1.setText("Continuous Model")
            self.equation_subheading1.setVisible(True)
            self.render_equation(
                self.equation_ax1,
                self.equation_figure1,
                self.equation_canvas1,
                r"$Q(t) = \int_0^t \dot{Q}(\tau)\,d\tau$",
                14,
                54,
            )

            self.equation_mid_divider.setVisible(True)
            self.equation_subheading2.setText("Numerical Model")
            self.equation_subheading2.setVisible(True)
            self.equation_canvas2.setVisible(True)
            self.render_equation(
                self.equation_ax2,
                self.equation_figure2,
                self.equation_canvas2,
                r"$Q_{i+1} = Q_i + \dot{Q}_i\Delta t_i$",
                14,
                34,
            )

            explanation = (
                f"<p style='margin:0px 0px {p_gap}px 0px;'>"
                "<b style='color:#23364D;'>Q</b> &mdash; Net transferred energy (J)</p>"
                f"<p style='margin:0px 0px {p_gap}px 0px;'>"
                "<b style='color:#23364D;'>Q&#775;</b> &mdash; Heat transfer rate (W)</p>"
                f"<p style='margin:0px 0px {p_gap_lg}px 0px;'>"
                "<b style='color:#23364D;'>&Delta;t</b> &mdash; Simulation time step (s)</p>"
                "<p style='margin:0px; color:#64748B;'>Displayed in kJ</p>"
            )

        eq_text_w = self._si(190, 132)
        self.equation_explanation_label.setText(explanation)
        self.equation_explanation_label.ensurePolished()
        self.equation_explanation_label.setMinimumHeight(
            self.equation_explanation_label.heightForWidth(eq_text_w)
            + self._si(4, 2)
        )

    # הפעלת השרטוט עבור הלשונית הפעילה בלבד
    def draw_graph(self):
        if self.main_window is None:
            return

        index = self.simulation_selector.currentIndex()
        if index < 0 or index >= len(self.main_window.simulation_history):
            return

        simulation = self.main_window.simulation_history[index]
        current_tab = self.graph_tabs.currentIndex()

        if current_tab == 0:
            self.draw_temperature_graph(simulation)
        elif current_tab == 1:
            self.draw_heat_transfer_rate_graph(simulation)
        elif current_tab == 2:
            self.draw_cumulative_heat_transfer_graph(simulation)

    # הוספת עקומת הגוף שנבחר לגרף הטמפרטורה ללא מחיקת עקומות קיימות
    def draw_temperature_graph(self, simulation):
        number = simulation["number"]
        material1 = simulation["material1"]
        material2 = simulation["material2"]
        selected_body = self.body_selector.currentText()

        # שרטוט הגוף שנבחר רק אם אינו מוצג כבר בגרף
        if selected_body == "Body 1":
            if self.body1_displayed:
                return
            self.ax.plot(
                simulation["time"],
                simulation["temperature1"],
                label=f"Body 1 ({material1})",
                color="#DC2626",
                linewidth=2.2,
            )
            self.body1_displayed = True
        elif selected_body == "Body 2":
            if self.body2_displayed:
                return
            self.ax.plot(
                simulation["time"],
                simulation["temperature2"],
                label=f"Body 2 ({material2})",
                color="#2871B8",
                linewidth=2.2,
            )
            self.body2_displayed = True

        # עדכון הכותרת, המקרא, גבולות הצירים והיסטוריית הניווט
        self.ax.set_title(
            f"Simulation {number} - Temperature vs. Time",
            color="#23364D",
            fontsize=self._sm(13, 9.0),
            fontweight="bold",
            pad=self._sm(12, 6.0),
        )
        self.ax.legend(
            facecolor="#FFFFFF",
            edgecolor="#CBD5E1",
            frameon=True,
            fontsize=self._sm(10, 7.5),
        )
        self.ax.relim()
        self.ax.autoscale()
        self.canvas.draw()
        self.toolbar.update()
        self.toolbar.push_current()

        # חישוב קצב מעבר החום בין הגופים
    def calculate_heat_transfer_rate(self, simulation):
        temperature1 = simulation["temperature1"]
        temperature2 = simulation["temperature2"]
        conductance = simulation["conductance"]

        rates = []

        for i in range(len(temperature1)):
            rate = conductance * (temperature1[i] - temperature2[i])
            rates.append(rate)

        return rates

    # הוספת עקומת קצב מעבר החום של הסימולציה הנבחרת להשוואה
    def draw_heat_transfer_rate_graph(self, simulation):
        number = simulation["number"]
        if number in self.rate_displayed_simulations:
            return

        rates = self.calculate_heat_transfer_rate(simulation)
        if len(rates) == 0:
            return

        # קביעת צבע וסגנון קו קבועים לפי מספר הסימולציה
        color_index = (number - 1) % len(self.simulation_colors)
        style_index = ((number - 1) // len(self.simulation_colors)) % len(
            self.simulation_linestyles
        )
        color = self.simulation_colors[color_index]
        linestyle = self.simulation_linestyles[style_index]

        self.rate_ax.plot(
            simulation["time"],
            rates,
            label=f"Simulation {number}",
            color=color,
            linestyle=linestyle,
            linewidth=2.2,
        )
        self.rate_displayed_simulations.append(number)

        # עדכון הכותרת הכללית, המקרא, גבולות הצירים והיסטוריית הניווט
        self.rate_ax.set_title(
            "Heat Transfer Rate vs. Time",
            color="#23364D",
            fontsize=self._sm(13, 9.0),
            fontweight="bold",
            pad=self._sm(12, 6.0),
        )
        self.rate_ax.legend(
            facecolor="#FFFFFF",
            edgecolor="#CBD5E1",
            frameon=True,
            fontsize=self._sm(10, 7.5),
        )
        self.rate_ax.margins(x=0.05, y=0.05)
        self.rate_ax.relim()
        self.rate_ax.autoscale()
        self.rate_canvas.draw()
        self.rate_toolbar.update()
        self.rate_toolbar.push_current()

        # חישוב אנרגיית החום המצטברת בין הגופים
    def calculate_cumulative_heat_transfer(self, simulation):
        time = simulation["time"]
        temperature1 = simulation["temperature1"]
        temperature2 = simulation["temperature2"]
        conductance = simulation["conductance"]

        if len(time) == 0:
            return []

        cumulative_kj = [0.0]
        total_energy_joules = 0.0

        # חישוב כמות החום שעברה בכל צעד זמן
        for i in range(1, len(time)):
            dt = time[i] - time[i - 1]
            rate = conductance * (temperature1[i - 1] - temperature2[i - 1])

            total_energy_joules += rate * dt
            cumulative_kj.append(total_energy_joules / 1000.0)

        return cumulative_kj

    # הוספת עקומת מעבר החום המצטבר של הסימולציה הנבחרת להשוואה
    def draw_cumulative_heat_transfer_graph(self, simulation):
        number = simulation["number"]
        if number in self.cumulative_displayed_simulations:
            return

        cumulative_kj = self.calculate_cumulative_heat_transfer(simulation)
        if len(cumulative_kj) == 0:
            return

        # קביעת צבע וסגנון קו קבועים לפי מספר הסימולציה
        color_index = (number - 1) % len(self.simulation_colors)
        style_index = ((number - 1) // len(self.simulation_colors)) % len(
            self.simulation_linestyles
        )
        color = self.simulation_colors[color_index]
        linestyle = self.simulation_linestyles[style_index]

        self.cumulative_ax.plot(
            simulation["time"],
            cumulative_kj,
            label=f"Simulation {number}",
            color=color,
            linestyle=linestyle,
            linewidth=2.2,
        )
        self.cumulative_displayed_simulations.append(number)

        # עדכון הכותרת הכללית, המקרא, גבולות הצירים והיסטוריית הניווט
        self.cumulative_ax.set_title(
            "Cumulative Heat Transfer vs. Time",
            color="#23364D",
            fontsize=self._sm(13, 9.0),
            fontweight="bold",
            pad=self._sm(12, 6.0),
        )
        self.cumulative_ax.legend(
            facecolor="#FFFFFF",
            edgecolor="#CBD5E1",
            frameon=True,
            fontsize=self._sm(10, 7.5),
        )
        self.cumulative_ax.margins(x=0.05, y=0.05)
        self.cumulative_ax.relim()
        self.cumulative_ax.autoscale()
        self.cumulative_canvas.draw()
        self.cumulative_toolbar.update()
        self.cumulative_toolbar.push_current()

    # ניקוי גרף הטמפרטורה ואיפוס המעקב וההיסטוריה שלו
    def clear_temperature_graph(self):
        self.body1_displayed = False
        self.body2_displayed = False
        self.ax.clear()
        self.style_axes("Temperature vs. Time")
        self.canvas.draw()
        self.toolbar.update()
        self.toolbar.push_current()

    # ניקוי גרף קצב מעבר החום ואיפוס המעקב וההיסטוריה שלו
    def clear_rate_graph(self):
        self.rate_displayed_simulations = []
        self.rate_ax.clear()
        self.style_axes(
            "Heat Transfer Rate vs. Time",
            self.rate_ax,
            self.rate_figure,
            "Heat Transfer Rate (W)",
        )
        self.rate_canvas.draw()
        self.rate_toolbar.update()
        self.rate_toolbar.push_current()

    # ניקוי גרף מעבר החום המצטבר ואיפוס המעקב וההיסטוריה שלו
    def clear_cumulative_graph(self):
        self.cumulative_displayed_simulations = []
        self.cumulative_ax.clear()
        self.style_axes(
            "Cumulative Heat Transfer vs. Time",
            self.cumulative_ax,
            self.cumulative_figure,
            "Transferred Energy (kJ)",
        )
        self.cumulative_canvas.draw()
        self.cumulative_toolbar.update()
        self.cumulative_toolbar.push_current()

    # ניקוי הגרף המוצג בלשונית הפעילה בלבד
    def clear_graph(self):
        current_tab = self.graph_tabs.currentIndex()
        if current_tab == 0:
            self.clear_temperature_graph()
        elif current_tab == 1:
            self.clear_rate_graph()
        elif current_tab == 2:
            self.clear_cumulative_graph()

    # ניקוי גרף הטמפרטורה בלבד בעת החלפת סימולציה ושמירת גרפי ההשוואה
    def simulation_changed(self):
        self.clear_temperature_graph()

    # עדכון רשימת הסימולציות והטבלה
    def refresh_simulations(self):
        if self.main_window is None:
            return

        # הוספת סימולציות חדשות בלבד לרשימת הבחירה
        current_count = self.simulation_selector.count()
        total_count = len(self.main_window.simulation_history)

        for i in range(current_count, total_count):
            number = self.main_window.simulation_history[i]["number"]
            self.simulation_selector.addItem(f"Simulation {number}")

        # הפעלת כפתור השרטוט ובחירת הסימולציה החדשה ביותר
        if total_count > 0:
            self.draw_button.setEnabled(True)
            if total_count > current_count:
                self.simulation_selector.setCurrentIndex(total_count - 1)
        else:
            self.draw_button.setEnabled(False)

        # עדכון טבלת הפרמטרים עבור כל הסימולציות
        self.update_parameters_table()

    # עדכון טבלת הפרמטרים עבור כל הסימולציות שהסתיימו
    def update_parameters_table(self):
        if self.main_window is None:
            return

        simulations = self.main_window.simulation_history

        # עדכון תווית מספר הסימולציות שהסתיימו
        count = len(simulations)
        if count == 1:
            self.simulations_count_label.setText("1 completed simulation")
        else:
            self.simulations_count_label.setText(f"{count} completed simulations")

        # הגדרת מספר העמודות וכותרותיהן
        self.parameters_table.setColumnCount(count + 2)

        headers = ["Category", "Parameter"]
        for simulation in simulations:
            headers.append(f"Simulation {simulation['number']}")
        self.parameters_table.setHorizontalHeaderLabels(headers)

        # מילוי נתוני כל הסימולציות בעמודות הטבלה
        sim_col_width = self._si(135, 96)
        for i in range(count):
            simulation = simulations[i]
            column = i + 2
            self.parameters_table.setColumnWidth(column, sim_col_width)

            # בדיקת הספק חימום משתנה עבור כל גוף בנפרד עם תמיכה בסימולציות קודמות
            is_power1_variable = simulation.get("heating_power1_variable", False)
            is_power2_variable = simulation.get("heating_power2_variable", False)

            power1_text = (
                "Variable"
                if is_power1_variable
                else f"{simulation['heating_power1']:.2f}"
            )
            power2_text = (
                "Variable"
                if is_power2_variable
                else f"{simulation['heating_power2']:.2f}"
            )

            values = [
                f"{simulation['conductance']:.2f}",
                f"{simulation['duration']:.2f}",
                simulation["material1"],
                f"{simulation['initial_temp1']:.2f}",
                f"{simulation['mass1']:.2f}",
                f"{simulation['heat_capacity1']:.2f}",
                power1_text,
                simulation["material2"],
                f"{simulation['initial_temp2']:.2f}",
                f"{simulation['mass2']:.2f}",
                f"{simulation['heat_capacity2']:.2f}",
                power2_text,
            ]

            for row in range(len(values)):
                if row == 1 or row == 6:
                    target_name = (
                        "tableSeparatorValueVariable"
                        if row == 6 and is_power1_variable
                        else "tableSeparatorValue"
                    )
                    existing_label = self.parameters_table.cellWidget(
                        row, column
                    )
                    if existing_label is None:
                        value_label = QLabel(values[row])
                        value_label.setObjectName(target_name)
                        value_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
                        self.parameters_table.setCellWidget(
                            row, column, value_label
                        )
                    else:
                        existing_label.setText(values[row])
                        if existing_label.objectName() != target_name:
                            existing_label.setObjectName(target_name)
                            existing_label.style().unpolish(existing_label)
                            existing_label.style().polish(existing_label)
                else:
                    item = QTableWidgetItem(values[row])
                    item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
                    if row == 11 and is_power2_variable:
                        item.setForeground(QColor("#B45309"))
                        font = item.font()
                        font.setWeight(QFont.Weight.DemiBold)
                        item.setFont(font)
                    self.parameters_table.setItem(row, column, item)

        # עדכון גובה הטבלה המורחבת אם נוספו עמודות הדורשות פס גלילה אופקי
        if self.parameters_table.isVisible():
            self.update_expanded_table_height()

    # מעבר בין מצב טבלה מקופלת (גרף מרבי + משוואה) למצב טבלה מורחבת (כל 12 השורות)
    def toggle_parameters_table(self):
        is_visible = not self.parameters_table.isVisible()
        self.parameters_table.setVisible(is_visible)
        self.table_divider.setVisible(is_visible)
        self.equation_section.setVisible(not is_visible)

        if is_visible:
            self.table_card.setSizePolicy(
                QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding
            )
            self.update_expanded_table_height()
            self.main_layout.setStretch(1, 1)
            self.main_layout.setStretch(2, 2)
            self.toggle_table_button.setText("Hide Simulation Parameters ▲")
        else:
            self.table_card.setMaximumHeight(16777215)
            self.table_card.setSizePolicy(
                QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Maximum
            )
            self.main_layout.setStretch(1, 1)
            self.main_layout.setStretch(2, 0)
            self.toggle_table_button.setText("Show Simulation Parameters ▼")
            self.update_equation_display(self.graph_tabs.currentIndex())

    # פתיחת חלון ייצוא הנתונים
    def open_export_window(self):
        self.export_window.refresh_options()
        self.export_window.show()

# הפעלת חלון הגרפים לבדיקה ישירה
if __name__ == "__main__":
    app = QApplication()
    with open("style.qss", encoding="utf-8") as f:
        app.setStyleSheet(f.read())
    window = GraphWindow()
    window.show()
    app.exec()
