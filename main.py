import sys
import os

from PySide6.QtWidgets import (
    QApplication,
    QMainWindow,
    QWidget,
    QLabel,
    QPushButton,
    QVBoxLayout,
    QHBoxLayout,
    QGridLayout,
    QGroupBox,
    QScrollArea,
    QFrame,
    QTableWidget,
    QTableWidgetItem,
    QHeaderView,
    QAbstractItemView,
    QSizePolicy,
    QTextEdit,
    QFileDialog,
    QMessageBox,
)

from PySide6.QtCore import Qt
from matplotlib.backends.backend_qtagg import FigureCanvasQTAgg as FigureCanvas

from utils.load_data import DataLoader
from utils.profiler import DataProfiler

data_loader = DataLoader()
profiler = DataProfiler()


class SummaryReportWindow(QMainWindow):

    def __init__(self, summary, parent=None):
        super().__init__(parent)

        self.summary = summary

        self.setWindowTitle("Summary Report")
        self.resize(1100, 780)

        self.setup_ui()

    def setup_ui(self):
        self.setStyleSheet("""
            QMainWindow { background:#F7F9FC; }
            QLabel { color:#374151; font-size:13px; }
            QGroupBox { background:white; color:#111827; font-size:15px; font-weight:700; border:1px solid #D1D5DB; border-radius:8px; margin-top:12px; padding-top:16px; }
            QGroupBox::title { subcontrol-origin: margin; left:14px; padding:0 6px; }
            QTableWidget { background:#FFFFFF; color:#374151; gridline-color:#E5E7EB; border:1px solid #E5E7EB; border-radius:6px; font-size:12px; }
            QHeaderView::section { background:#F3F4F6; color:#111827; font-weight:700; border:0; border-right:1px solid #E5E7EB; padding:6px; }
        """)

        scroll_area = QScrollArea()
        scroll_area.setWidgetResizable(True)
        scroll_area.setFrameShape(QFrame.NoFrame)
        self.setCentralWidget(scroll_area)

        container = QWidget()
        container.setStyleSheet("background:#F7F9FC;")
        scroll_area.setWidget(container)

        main_layout = QVBoxLayout(container)
        main_layout.setContentsMargins(18, 16, 18, 18)
        main_layout.setSpacing(12)

        title = QLabel("Summary Report")
        title.setStyleSheet("font-size:24px; font-weight:800; color:#1F3A5F; padding:0; margin:0;")
        main_layout.addWidget(title)

        self.add_dataset_information(main_layout)
        self.add_sales_analysis(main_layout)
        self.add_payment_analysis(main_layout)
        self.add_time_analysis(main_layout)
        self.add_visualizations(main_layout)
        main_layout.addStretch(1)

    def add_dataset_information(self, parent_layout):
        dataset_info = self.summary["dataset_information"]
        data_quality = self.summary["data_quality"]

        section, layout = self.create_section("Dataset Information")

        cards_layout = QGridLayout()
        cards_layout.setContentsMargins(0, 0, 0, 0)
        cards_layout.setHorizontalSpacing(10)
        cards_layout.setVerticalSpacing(10)

        cards_layout.addWidget(self.create_kpi_card("Total Rows", dataset_info["total_rows"]), 0, 0)
        cards_layout.addWidget(self.create_kpi_card("Total Columns", dataset_info["total_columns"]), 0, 1)
        cards_layout.addWidget(self.create_kpi_card("Memory Usage", self.format_memory(dataset_info["memory_usage"])), 0, 2)
        cards_layout.addWidget(self.create_kpi_card("Duplicate Rows", data_quality["duplicate_count"]), 0, 3)

        layout.addLayout(cards_layout)
        layout.addWidget(self.create_missing_values_table(
            data_quality["missing_values"],
            data_quality["missing_percentage"],
        ))

        parent_layout.addWidget(section)

    def add_sales_analysis(self, parent_layout):
        sales = self.summary["sales"]
        section, layout = self.create_section("Sales Analysis")

        layout.addWidget(self.create_table("Top 5 Categories", sales["top_5_categories"]))
        layout.addWidget(self.create_kpi_card("Total Quantity Sold", sales["total_quantity_sold"]))
        layout.addWidget(self.create_table("Category Summary Table", sales["category_summary"]))

        parent_layout.addWidget(section)

    def add_payment_analysis(self, parent_layout):
        payments = self.summary["payments"]
        section, layout = self.create_section("Payment Analysis")

        layout.addWidget(self.create_table("Payment Summary Table", payments["payment_summary"]))

        parent_layout.addWidget(section)

    def add_time_analysis(self, parent_layout):
        time_data = self.summary["time"]
        section, layout = self.create_section("Time Analysis")

        layout.addWidget(self.create_table("Monthly Sales Table", time_data["monthly_sales"]))
        layout.addWidget(self.create_table("Best Performing Month Per Year Table", time_data["best_month_per_year"]))

        parent_layout.addWidget(section)

    def add_visualizations(self, parent_layout):
        visualizations = self.summary["visualizations"]
        section, layout = self.create_section("Visualizations")

        chart_order = (
            ("Revenue by Category", visualizations["revenue_by_category"]),
            ("Transactions by Payment Method", visualizations["transaction_by_payment_method"]),
            ("Monthly Sales Trend", visualizations["monthly_sales"]),
        )

        for title, figure in chart_order:
            layout.addWidget(self.create_chart(title, figure))

        parent_layout.addWidget(section)

    def create_section(self, title):
        section = QGroupBox(title)
        layout = QVBoxLayout()
        layout.setContentsMargins(14, 10, 14, 14)
        layout.setSpacing(12)
        section.setLayout(layout)
        return section, layout

    def create_kpi_card(self, title, value):
        card = QFrame()
        card.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
        card.setMinimumHeight(82)
        card.setStyleSheet("QFrame { background:#F9FAFB; border:1px solid #E5E7EB; border-radius:8px; }")

        layout = QVBoxLayout(card)
        layout.setContentsMargins(14, 10, 14, 10)
        layout.setSpacing(4)

        title_label = QLabel(str(title))
        title_label.setStyleSheet("font-size:12px; font-weight:700; color:#6B7280; border:none; background:transparent;")

        value_label = QLabel(str(value))
        value_label.setStyleSheet("font-size:22px; font-weight:800; color:#1F3A5F; border:none; background:transparent;")
        value_label.setWordWrap(True)

        layout.addWidget(title_label)
        layout.addWidget(value_label)

        return card

    def create_table(self, title, data):
        wrapper = QFrame()
        wrapper.setStyleSheet("QFrame { background:#FFFFFF; border:0; }")

        layout = QVBoxLayout(wrapper)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(6)

        title_label = QLabel(title)
        title_label.setStyleSheet("font-size:13px; font-weight:800; color:#111827; padding:0;")
        layout.addWidget(title_label)

        table_data = self.prepare_table_data(data)
        table = QTableWidget()
        table.setAlternatingRowColors(True)
        table.setEditTriggers(QAbstractItemView.NoEditTriggers)
        table.setSelectionBehavior(QAbstractItemView.SelectRows)
        table.setRowCount(len(table_data.index))
        table.setColumnCount(len(table_data.columns))
        table.setHorizontalHeaderLabels([str(column).title() for column in table_data.columns])

        for row_index, (_, row) in enumerate(table_data.iterrows()):
            for column_index, value in enumerate(row):
                item = QTableWidgetItem(self.format_table_value(value))
                item.setTextAlignment(Qt.AlignCenter)
                table.setItem(row_index, column_index, item)

        table.resizeColumnsToContents()
        table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        table.verticalHeader().setVisible(False)
        table.setMinimumHeight(min(280, 52 + (len(table_data.index) * 30)))

        layout.addWidget(table)
        return wrapper

    def create_missing_values_table(self, missing_values, missing_percentage):
        rows = []

        for column_name in missing_values.index:
            rows.append((
                column_name,
                missing_values.loc[column_name],
                f"{missing_percentage.loc[column_name]:.2f}%",
            ))

        table = QTableWidget()
        table.setAlternatingRowColors(True)
        table.setEditTriggers(QAbstractItemView.NoEditTriggers)
        table.setSelectionBehavior(QAbstractItemView.SelectRows)
        table.setRowCount(len(rows))
        table.setColumnCount(3)
        table.setHorizontalHeaderLabels(["Column", "Missing Values", "Missing Percentage"])

        for row_index, row in enumerate(rows):
            for column_index, value in enumerate(row):
                item = QTableWidgetItem(str(value))
                item.setTextAlignment(Qt.AlignCenter)
                table.setItem(row_index, column_index, item)

        table.resizeColumnsToContents()
        table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        table.verticalHeader().setVisible(False)
        table.setMinimumHeight(min(300, 52 + (len(rows) * 30)))

        wrapper = QFrame()
        wrapper.setStyleSheet("QFrame { background:#FFFFFF; border:0; }")

        layout = QVBoxLayout(wrapper)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(6)

        title_label = QLabel("Missing Values Summary")
        title_label.setStyleSheet("font-size:13px; font-weight:800; color:#111827; padding:0;")

        layout.addWidget(title_label)
        layout.addWidget(table)
        return wrapper

    def create_chart(self, title, figure):
        wrapper = QFrame()
        wrapper.setStyleSheet("QFrame { background:#FFFFFF; border:1px solid #E5E7EB; border-radius:8px; }")

        layout = QVBoxLayout(wrapper)
        layout.setContentsMargins(12, 10, 12, 12)
        layout.setSpacing(8)

        title_label = QLabel(title)
        title_label.setStyleSheet("font-size:13px; font-weight:800; color:#111827; border:none; background:transparent;")

        canvas = FigureCanvas(figure)
        canvas.setMinimumHeight(360)
        canvas.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)

        layout.addWidget(title_label)
        layout.addWidget(canvas)

        return wrapper

    def prepare_table_data(self, data):
        if hasattr(data, "to_frame") and not hasattr(data, "columns"):
            data = data.to_frame()

        table_data = data.copy()

        if hasattr(table_data, "index") and any(name is not None for name in table_data.index.names):
            table_data = table_data.reset_index()

        return table_data

    def format_memory(self, bytes_used):
        value = float(bytes_used)

        for unit in ("B", "KB", "MB", "GB"):
            if value < 1024 or unit == "GB":
                return f"{value:.2f} {unit}"
            value /= 1024

    def format_table_value(self, value):
        if isinstance(value, float):
            return f"{value:,.2f}"
        return str(value)


class DataCleaningApp(QMainWindow):

    def __init__(self):
        super().__init__()

        self.df = None

        self.setWindowTitle("Data Cleaning & Profiling Tool")
        self.resize(900, 560)

        self.setup_ui()

    def setup_ui(self):

        # ==========================
        # Central Widget
        # ==========================

        central_widget = QWidget()
        central_widget.setStyleSheet("background:#F7F9FC;")
        self.setCentralWidget(central_widget)

        self.main_layout = QVBoxLayout(central_widget)
        self.main_layout.setContentsMargins(18, 14, 18, 14)
        self.main_layout.setSpacing(8)
        self.main_layout.setAlignment(Qt.AlignTop)

        # ==========================
        # Header
        # ==========================

        title = QLabel("DATA CLEANING & PROFILING TOOL")
        title.setAlignment(Qt.AlignCenter)
        title.setStyleSheet("font-size:24px; font-weight:700; color:#1F3A5F; margin:0; padding:0;")

        subtitle = QLabel("Upload → Analyze → Download")
        subtitle.setAlignment(Qt.AlignCenter)
        subtitle.setStyleSheet("font-size:13px; color:#6B7280; margin:0; padding:0;")

        header_layout = QVBoxLayout()
        header_layout.setContentsMargins(0, 0, 0, 2)
        header_layout.setSpacing(2)
        header_layout.addWidget(title)
        header_layout.addWidget(subtitle)

        self.main_layout.addLayout(header_layout)

        # ==========================
        # Shared Styling
        # ==========================

        group_style = """
            QGroupBox { background:white; font-size:14px; font-weight:700; color:#1F2937; border:1px solid #D1D5DB; border-radius:7px; margin-top:7px; padding-top:13px; }
            QGroupBox::title { subcontrol-origin: margin; left:12px; padding:0 5px; }
        """

        label_style = "font-size:13px; color:#374151; padding:0; margin:0;"

        action_button_style = """
            QPushButton { background:#1976D2; color:white; font-size:13px; font-weight:700; border:none; border-radius:5px; padding:7px 12px; }
            QPushButton:hover { background:#1565C0; }
            QPushButton:pressed { background:#0D47A1; }
            QPushButton:disabled { background:#D1D5DB; color:#6B7280; }
        """

        # ==========================
        # Dataset Status
        # ==========================

        status_box = QGroupBox("Dataset Status")
        status_box.setStyleSheet(group_style)

        status_layout = QVBoxLayout()
        status_layout.setContentsMargins(14, 8, 14, 10)
        status_layout.setSpacing(4)

        self.dataset_status = QLabel("Status   : No dataset loaded")
        self.rows_label = QLabel("Rows      : --")
        self.columns_label = QLabel("Columns   : --")
        

        for label in (
            self.dataset_status,
            self.rows_label,
            self.columns_label,
            
        ):
            label.setStyleSheet(label_style)
            status_layout.addWidget(label)

        status_box.setLayout(status_layout)
        self.main_layout.addWidget(status_box)

        # ==========================
        # Upload Dataset
        # ==========================

        upload_box = QGroupBox("Upload Dataset")
        upload_box.setStyleSheet(group_style)

        upload_layout = QVBoxLayout()
        upload_layout.setContentsMargins(14, 8, 14, 12)
        upload_layout.setSpacing(8)

        instruction = QLabel(
            "You can upload your file here.\n"
            "Only CSV (.csv) and Excel (.xlsx, .xls) files are allowed."
        )

        instruction.setWordWrap(True)
        instruction.setStyleSheet("font-size:13px; color:#4B5563; padding:0; margin:0;")

        upload_layout.addWidget(instruction)

        browse_layout = QHBoxLayout()
        browse_layout.setContentsMargins(0, 0, 0, 0)
        browse_layout.setSpacing(10)

        self.browse_button = QPushButton("Browse File")
        self.browse_button.setFixedHeight(34)

        self.browse_button.setStyleSheet("""
            QPushButton { background:#1976D2; color:white; font-size:13px; font-weight:700; border:none; border-radius:5px; padding:6px 14px; }
            QPushButton:hover { background:#1565C0; }
            QPushButton:pressed { background:#0D47A1; }
        """)

        self.file_label = QLabel("No file selected")
        self.file_label.setStyleSheet("font-size:13px; color:#6B7280; padding:0; margin:0;")

        browse_layout.addWidget(self.browse_button)
        browse_layout.addWidget(self.file_label, 1)

        upload_layout.addLayout(browse_layout)

        upload_box.setLayout(upload_layout)

        self.main_layout.addWidget(upload_box)

        # ==========================
        # Actions
        # ==========================

        actions_box = QGroupBox("Actions")
        actions_box.setStyleSheet(group_style)

        actions_layout = QGridLayout()
        actions_layout.setContentsMargins(14, 8, 14, 12)
        actions_layout.setHorizontalSpacing(10)
        actions_layout.setVerticalSpacing(8)

        self.summary_button = QPushButton("Show Summary")
        self.download_csv_button = QPushButton("Download Clean Dataset (CSV)")
        self.download_excel_button = QPushButton("Download Clean Dataset (Excel)")
        self.download_pdf_button = QPushButton("Download Summary Report (PDF)")

        action_buttons = (
            self.summary_button,
            self.download_csv_button,
            self.download_excel_button,
            self.download_pdf_button,
        )

        for button in action_buttons:
            button.setFixedHeight(34)
            button.setEnabled(False)
            button.setStyleSheet(action_button_style)

        actions_layout.addWidget(self.summary_button, 0, 0)
        actions_layout.addWidget(self.download_csv_button, 0, 1)
        actions_layout.addWidget(self.download_excel_button, 1, 0)
        actions_layout.addWidget(self.download_pdf_button, 1, 1)

        actions_box.setLayout(actions_layout)
        self.main_layout.addWidget(actions_box)

        # ==========================
        # Output
        # ==========================

        output_box = QGroupBox("Output")
        output_box.setStyleSheet(group_style)

        output_layout = QVBoxLayout()
        output_layout.setContentsMargins(14, 8, 14, 12)
        output_layout.setSpacing(6)

        self.output_text = QTextEdit()
        self.output_text.setReadOnly(True)
        self.output_text.setMinimumHeight(110)
        self.output_text.setPlainText("Output will appear here...")
        self.output_text.setStyleSheet("QTextEdit { background:#F9FAFB; color:#374151; font-size:13px; border:1px solid #D1D5DB; border-radius:5px; padding:8px; }")

        output_layout.addWidget(self.output_text)
        output_box.setLayout(output_layout)
        self.main_layout.addWidget(output_box)
        self.main_layout.addStretch(1)

        # ==========================
        # Status Bar
        # ==========================

        self.statusBar().setStyleSheet("QStatusBar { background:#F3F4F6; color:#374151; font-size:12px; padding:2px 8px; }")
        self.statusBar().showMessage("Status: Waiting for dataset...")

        # ==========================
        # Signals
        # ==========================

        self.browse_button.clicked.connect(self.select_file)
        self.summary_button.clicked.connect(self.show_summary)
        self.download_csv_button.clicked.connect(self.download_csv)
        self.download_excel_button.clicked.connect(self.download_excel)
        self.download_pdf_button.clicked.connect(self.download_pdf)

    # ==========================
    # Browse File
    # ==========================

    def select_file(self):

        file_path, _ = QFileDialog.getOpenFileName(
            self,
            "Select Dataset",
            "",
            "CSV Files (*.csv);;Excel Files (*.xlsx *.xls)"
        )

        if not file_path:
            return

        try:
            self.df, rows, columns = profiler.load_dataset(file_path)
        except ValueError as error:
            error_message = str(error)
            self.df = None
            self.dataset_status.setText("Status   : Failed to Load Dataset")
            self.rows_label.setText("Rows      : --")
            self.columns_label.setText("Columns   : --")
            
            self.file_label.setText("No file selected")
            for button in (
                self.summary_button,
                self.download_csv_button,
                self.download_excel_button,
                self.download_pdf_button,
            ):
                button.setEnabled(False)
            self.statusBar().showMessage(f"Status: {error_message}")
            QMessageBox.warning(self, "Dataset Load Error", error_message)
            return
        except Exception as error:
            error_message = str(error)
            self.df = None
            self.dataset_status.setText("Status   : Failed to Load Dataset")
            self.rows_label.setText("Rows      : --")
            self.columns_label.setText("Columns   : --")
            self.file_label.setText("No file selected")
            for button in (
                self.summary_button,
                self.download_csv_button,
                self.download_excel_button,
                self.download_pdf_button,
            ):
                button.setEnabled(False)
            self.statusBar().showMessage(f"Status: {error_message}")
            QMessageBox.warning(self, "Dataset Load Error", error_message)
            return

        self.file_label.setText(os.path.basename(file_path))
        self.dataset_status.setText("Status   : Dataset Loaded")
        self.rows_label.setText(f"Rows      : {rows}")
        self.columns_label.setText(f"Columns   : {columns}")

        for button in (
            self.summary_button,
            self.download_csv_button,
            self.download_excel_button,
            self.download_pdf_button,
        ):
            button.setEnabled(True)

        self.statusBar().showMessage("Status: Dataset loaded successfully.")

    # ==========================
    # Placeholder Actions
    # ==========================

    def show_summary(self):
        if self.df is None:
            QMessageBox.warning(self, "Summary Report", "Please upload a valid dataset first.")
            return

        try:
            summary = profiler.generate_summary(self.df)
        except Exception as error:
            error_message = str(error)
            self.statusBar().showMessage(f"Status: {error_message}")
            QMessageBox.warning(self, "Summary Report Error", error_message)
            return

        self.summary_window = SummaryReportWindow(summary, self)
        self.summary_window.show()
        self.output_text.setPlainText("Summary report opened.")
        self.statusBar().showMessage("Status: Summary report generated.")

    def download_csv(self):
        self.download_cleaned_data(
            default_filename="Cleaned_Retail_Sales_Data.csv",
            file_filter="CSV Files (*.csv)",
            extension=".csv",
            save_method="to_csv",
            report_name="CSV"
        )

    def download_excel(self):
        self.download_cleaned_data(
            default_filename="Cleaned_Retail_Sales_Data.xlsx",
            file_filter="Excel Files (*.xlsx)",
            extension=".xlsx",
            save_method="to_excel",
            report_name="Excel"
        )

    def download_cleaned_data(self, default_filename, file_filter, extension, save_method, report_name):
        if self.df is None:
            QMessageBox.warning(self, "Download Clean Dataset", "Please upload a dataset first.")
            return

        try:
            cleaned_df = data_loader.clean_data(self.df)
        except Exception as error:
            error_message = str(error)
            self.statusBar().showMessage(f"Status: {error_message}")
            QMessageBox.critical(self, "Data Cleaning Error", error_message)
            return

        output_path, _ = QFileDialog.getSaveFileName(
            self,
            f"Save Clean Dataset ({report_name})",
            default_filename,
            file_filter
        )

        if not output_path:
            return

        if not output_path.lower().endswith(extension):
            output_path += extension

        try:
            if save_method == "to_csv":
                cleaned_df.to_csv(output_path, index=False)
            elif save_method == "to_excel":
                cleaned_df.to_excel(output_path, index=False)
        except Exception as error:
            error_message = str(error)
            self.statusBar().showMessage(f"Status: {error_message}")
            QMessageBox.critical(self, "Save Error", error_message)
            return

        self.output_text.setPlainText(f"Cleaned {report_name} dataset saved successfully:\n{output_path}")
        self.statusBar().showMessage(f"Status: Cleaned {report_name} dataset saved successfully.")
        QMessageBox.information(
            self,
            "Dataset Saved",
            f"The cleaned dataset has been saved successfully:\n{output_path}"
        )

    def download_pdf(self):
        if self.df is None:
            QMessageBox.warning(self, "Download Summary Report", "Please upload a dataset first.")
            return

        try:
            summary = profiler.generate_summary(self.df)
        except Exception as error:
            error_message = str(error)
            self.statusBar().showMessage(f"Status: {error_message}")
            QMessageBox.critical(self, "Summary Generation Error", error_message)
            return

        output_path, _ = QFileDialog.getSaveFileName(
            self,
            "Save Summary Report",
            "Retail_Sales_Report.pdf",
            "PDF Files (*.pdf)"
        )

        if not output_path:
            return

        if not output_path.lower().endswith(".pdf"):
            output_path += ".pdf"

        try:
            saved_path = profiler.generate_pdf_report(summary, output_path)
        except Exception as error:
            error_message = str(error)
            self.statusBar().showMessage(f"Status: {error_message}")
            QMessageBox.critical(self, "PDF Report Error", error_message)
            return

        self.output_text.setPlainText(f"Summary report saved successfully:\n{saved_path}")
        self.statusBar().showMessage("Status: Summary PDF report saved successfully.")
        QMessageBox.information(
            self,
            "Report Saved",
            f"The summary report has been saved successfully:\n{saved_path}"
        )


if __name__ == "__main__":

    app = QApplication(sys.argv)

    window = DataCleaningApp()
    window.show()

    sys.exit(app.exec())
