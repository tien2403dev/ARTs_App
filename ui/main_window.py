from PyQt5.QtWidgets import (
    QWidget,
    QPushButton,
    QFileDialog,
    QVBoxLayout,
    QHBoxLayout,
    QGridLayout,
    QTableView,
    QMessageBox,
    QProgressBar,
    QTabWidget,
    QComboBox,
    QLabel,
    QListWidget,
    QListWidgetItem
)

from workers.import_worker import (
    ImportWorker
)

from services.sqlite_service import (
    SQLiteService
)

from ui.table_model import (
    TableModel
)


class MainWindow(QWidget):

    def __init__(self):

        super().__init__()

        self.db = SQLiteService()

        self.init_ui()

    def init_ui(self):

        self.resize(
            1400,
            800
        )

        self.setWindowTitle(
            "ARTs App"
        )

        self.btn_load = QPushButton(
            "Load Excel Files"
        )

        # self.progress = QProgressBar()
        #
        # self.table = QTableView()
        self.progress = QProgressBar()
        #BO LOC
        # =====================
        # FILTER
        # =====================

        self.cmb_eqp = QComboBox()
        self.cmb_handler = QComboBox()
        self.cmb_zone = QComboBox()
        self.cmb_slot = QComboBox()
        self.cmb_model = QComboBox()
        self.cmb_date = QComboBox()
        #bộ lọc mã lỗi
        self.scrap_filter = QListWidget()
        self.scrap_filter.setMaximumWidth(180)
        self.scrap_filter.setMinimumWidth(150)

        for combo in [
            self.cmb_eqp,
            self.cmb_handler,
            self.cmb_zone,
            self.cmb_slot,
            self.cmb_model,
            self.cmb_date
        ]:
            for combo in [
                self.cmb_eqp,
                self.cmb_handler,
                self.cmb_zone,
                self.cmb_slot,
                self.cmb_model,
                self.cmb_date
            ]:
                combo.addItem("All")

                combo.setMinimumWidth(
                    150
                )

            combo.addItem("All")
        self.btn_apply = QPushButton(
            "Apply"
        )

        self.btn_reset = QPushButton(
            "Reset"
        )
        #TẠO LAYOUT CHO BỘ LỌC
        filter_layout = QGridLayout()

        filter_layout.addWidget(
            QLabel("EQP"),
            0,
            0
        )

        filter_layout.addWidget(
            self.cmb_eqp,
            0,
            1
        )

        filter_layout.addWidget(
            QLabel("Handler"),
            0,
            2
        )

        filter_layout.addWidget(
            self.cmb_handler,
            0,
            3
        )

        filter_layout.addWidget(
            QLabel("Zone"),
            0,
            4
        )

        filter_layout.addWidget(
            self.cmb_zone,
            0,
            5
        )

        filter_layout.addWidget(
            QLabel("Slot"),
            1,
            0
        )

        filter_layout.addWidget(
            self.cmb_slot,
            1,
            1
        )

        filter_layout.addWidget(
            QLabel("Model"),
            1,
            2
        )

        filter_layout.addWidget(
            self.cmb_model,
            1,
            3
        )

        filter_layout.addWidget(
            QLabel("Date"),
            1,
            4
        )

        filter_layout.addWidget(
            self.cmb_date,
            1,
            5
        )
        filter_layout.addWidget(
            QLabel("Error Code"),
            0,
            6
        )

        filter_layout.addWidget(
            self.scrap_filter,
            1,
            6,
            2,
            1
        )

        filter_layout.addWidget(
            self.btn_apply,
            2,
            4
        )

        filter_layout.addWidget(
            self.btn_reset,
            2,
            5
        )
        filter_layout.setHorizontalSpacing(
            15
        )

        filter_layout.setVerticalSpacing(
            10
        )

        self.tabs = QTabWidget()
        # =====================
        # TABS
        # =====================

        self.input_table = QTableView()

        self.summary_table = QTableView()

        self.analyze_table = QTableView()
        self.chart_widget = QWidget()

        self.tabs.addTab(
            self.input_table,
            "Input"
        )
        self.tabs.addTab(
            self.chart_widget,
            "Handler"
        )
        self.tabs.addTab(
            self.summary_table,
            "Summary"
        )
        self.tabs.addTab(
            self.analyze_table,
            "Analyze"
        )



        # self.tabs.addTab(
        #     self.input_table,
        #     "Input"
        # )

        layout = QVBoxLayout()

        layout.addWidget(
            self.btn_load
        )

        # layout.addWidget(
        #     self.progress
        # )
        #
        # layout.addWidget(
        #     self.table
        # )
        # layout.addWidget(
        #     self.progress
        # )
        #
        # layout.addWidget(
        #     self.tabs
        # )
        layout.addWidget(
            self.progress
        )

        layout.addLayout(
            filter_layout
        )

        layout.addWidget(
            self.tabs
        )

        self.setLayout(layout)

        self.btn_load.clicked.connect(
            self.load_files
        )

    def load_files(self):

        files, _ = QFileDialog.getOpenFileNames(
            self,
            "Select Excel Files",
            "",
            "Excel Files (*.xlsx *.xls)"
        )

        if not files:
            return

        self.worker = ImportWorker(
            files
        )

        self.worker.progress.connect(
            self.progress.setValue
        )

        self.worker.finished.connect(
            self.load_table
        )

        self.worker.error.connect(
            self.show_error
        )

        self.worker.start()

    def load_table(self):

        data = self.db.get_all_data()

        headers = self.db.get_headers()

        model = TableModel(
            data,
            headers
        )

        self.input_table.setModel(
            model
        )
        ####LOAD DỮ LIỆU BỘ LỌC
        self.load_filter_values()
        self.load_scrap_filter()

        QMessageBox.information(
            self,
            "Done",
            "Import Success"
        )

    ####LOAD DỮ LIỆU CHO BỘ LỌC
    def load_filter_values(self):

        self.cmb_eqp.clear()
        self.cmb_handler.clear()
        self.cmb_zone.clear()
        self.cmb_slot.clear()
        self.cmb_model.clear()
        self.cmb_date.clear()

        self.cmb_eqp.addItem("All")
        self.cmb_handler.addItem("All")
        self.cmb_zone.addItem("All")
        self.cmb_slot.addItem("All")
        self.cmb_model.addItem("All")
        self.cmb_date.addItem("All")

        self.cmb_eqp.addItems(
            self.db.get_distinct_values(
                "EQP"
            )
        )

        self.cmb_handler.addItems(
            self.db.get_distinct_values(
                "Handler"
            )
        )

        self.cmb_zone.addItems(
            self.db.get_distinct_values(
                "ZONE"
            )
        )

        self.cmb_slot.addItems(
            self.db.get_distinct_values(
                "SLOT"
            )
        )

        self.cmb_model.addItems(
            self.db.get_distinct_values(
                "Model"
            )
        )

        self.cmb_date.addItems(
            self.db.get_distinct_values(
                "File_Date"
            )
        )
    ##LOAD dữ liệu cho mã lỗi
    def load_scrap_filter(self):

        self.scrap_filter.clear()

        codes = self.db.get_scrap_codes()

        for code in codes:
            item = QListWidgetItem(code)

            item.setCheckState(
                0
            )

            self.scrap_filter.addItem(
                item
            )

    def show_error(
        self,
        msg
    ):

        QMessageBox.critical(
            self,
            "Error",
            msg
        )