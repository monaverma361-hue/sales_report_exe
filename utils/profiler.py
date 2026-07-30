import os
from datetime import datetime
from io import BytesIO

from utils.analyzer import DataAnalyzer
from utils.load_data import DataLoader
from utils.visualization import DataVisualization


class DataProfiler:
    """
    Coordinates dataset profiling by collecting outputs from the existing
    loader, analyzer, and visualization modules.
    """

    def __init__(self, loader=None, analyzer=None, visualization=None):
        self.loader = loader or DataLoader()
        self.analyzer = analyzer or DataAnalyzer()
        self.visualization = visualization or DataVisualization()

    def load_dataset(self, file_path):
        return self.loader.load_dataset(file_path)

    def generate_summary(self, df):
        rows, columns = df.shape
        memory_usage = df.memory_usage(deep=True).sum()

        missing_value, missing_percentage, duplicate_count, duplicate_index = (
            self.analyzer.missing_duplicate(df)
        )

        total_revenue, avg_transaction_value, highest_transaction, lowest_transaction = (
            self.analyzer.transaction_insight(df)
        )

        top_5_categories, total_quantity_sold, category_summary = (
            self.analyzer.sales_analysis(df)
        )

        payment_summary = self.analyzer.payment_summary(df)
        monthly_sales, best_month_per_year = self.analyzer.time_analysis(df.copy())

        return {
            "dataset_information": {
                "total_rows": rows,
                "total_columns": columns,
                "memory_usage": memory_usage,
            },
            "data_quality": {
                "missing_values": missing_value,
                "missing_percentage": missing_percentage,
                "duplicate_count": duplicate_count,
                "duplicate_index": duplicate_index,
            },
            "transactions": {
                "total_revenue": total_revenue,
                "average_transaction_value": avg_transaction_value,
                "highest_transaction": highest_transaction,
                "lowest_transaction": lowest_transaction,
            },
            "sales": {
                "top_5_categories": top_5_categories,
                "total_quantity_sold": total_quantity_sold,
                "category_summary": category_summary,
            },
            "payments": {
                "payment_summary": payment_summary,
            },
            "time": {
                "monthly_sales": monthly_sales,
                "best_month_per_year": best_month_per_year,
            },
            "visualizations": self._generate_visualizations(df.copy()),
        }

    def _generate_visualizations(self, df):
        return {
            "revenue_by_category": self.visualization.revenue_by_category(df.copy()),
            "transaction_by_payment_method": self.visualization.transaction_by_payment_method(df.copy()),
            "monthly_sales": self.visualization.monthly_sales(df.copy()),
        }

    def generate_pdf_report(self, summary, output_path):
        from reportlab.lib import colors
        from reportlab.lib.enums import TA_CENTER
        from reportlab.lib.pagesizes import A4
        from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
        from reportlab.lib.units import inch
        from reportlab.platypus import (
            Image,
            PageBreak,
            Paragraph,
            SimpleDocTemplate,
            Spacer,
            Table,
            TableStyle,
        )

        output_directory = os.path.dirname(output_path)
        if output_directory:
            os.makedirs(output_directory, exist_ok=True)

        doc = SimpleDocTemplate(
            output_path,
            pagesize=A4,
            rightMargin=36,
            leftMargin=36,
            topMargin=42,
            bottomMargin=36,
        )

        styles = getSampleStyleSheet()
        title_style = ParagraphStyle(
            "ReportTitle",
            parent=styles["Title"],
            fontName="Helvetica-Bold",
            fontSize=22,
            leading=28,
            textColor=colors.HexColor("#1F3A5F"),
            alignment=TA_CENTER,
            spaceAfter=10,
        )
        subtitle_style = ParagraphStyle(
            "ReportSubtitle",
            parent=styles["Normal"],
            fontSize=10,
            leading=14,
            textColor=colors.HexColor("#6B7280"),
            alignment=TA_CENTER,
            spaceAfter=18,
        )
        heading_style = ParagraphStyle(
            "SectionHeading",
            parent=styles["Heading2"],
            fontName="Helvetica-Bold",
            fontSize=14,
            leading=18,
            textColor=colors.HexColor("#111827"),
            spaceBefore=12,
            spaceAfter=8,
        )
        body_style = ParagraphStyle(
            "Body",
            parent=styles["BodyText"],
            fontSize=10,
            leading=14,
            textColor=colors.HexColor("#374151"),
            spaceAfter=8,
        )

        elements = [
            Paragraph("Retail Sales Data Analysis Report", title_style),
            Paragraph(
                f"Date and Time Generated: {datetime.now().strftime('%d %B %Y, %I:%M %p')}",
                subtitle_style,
            ),
        ]

        dataset_info = summary["dataset_information"]
        data_quality = summary["data_quality"]
        sales = summary["sales"]
        payments = summary["payments"]
        time_data = summary["time"]
        visualizations = summary["visualizations"]

        elements.append(Paragraph("Dataset Information", heading_style))
        elements.append(self._pdf_key_value_table([
            ("Total Rows", dataset_info["total_rows"]),
            ("Total Columns", dataset_info["total_columns"]),
            ("Memory Usage", self._format_memory(dataset_info["memory_usage"])),
            ("Duplicate Rows", data_quality["duplicate_count"]),
        ]))
        elements.append(Spacer(1, 10))
        elements.append(Paragraph("Missing Values Summary", body_style))
        elements.append(self._pdf_missing_values_table(
            data_quality["missing_values"],
            data_quality["missing_percentage"],
        ))

        elements.append(Paragraph("Sales Analysis", heading_style))
        elements.append(Paragraph("Top Categories", body_style))
        elements.append(self._pdf_data_table(sales["top_5_categories"]))
        elements.append(Spacer(1, 10))
        elements.append(self._pdf_key_value_table([
            ("Total Quantity Sold", sales["total_quantity_sold"]),
        ]))
        elements.append(Spacer(1, 10))
        elements.append(Paragraph("Category Summary Table", body_style))
        elements.append(self._pdf_data_table(sales["category_summary"]))

        elements.append(Paragraph("Payment Analysis", heading_style))
        elements.append(Paragraph("Payment Summary Table", body_style))
        elements.append(self._pdf_data_table(payments["payment_summary"]))

        elements.append(Paragraph("Time Analysis", heading_style))
        elements.append(Paragraph("Monthly Sales", body_style))
        elements.append(self._pdf_data_table(time_data["monthly_sales"]))
        elements.append(Spacer(1, 10))
        elements.append(Paragraph("Best Performing Month Per Year", body_style))
        elements.append(self._pdf_data_table(time_data["best_month_per_year"]))

        elements.append(PageBreak())
        elements.append(Paragraph("Visualizations", heading_style))
        chart_order = (
            ("Revenue by Category", visualizations.get("revenue_by_category")),
            ("Transactions by Payment Method", visualizations.get("transaction_by_payment_method")),
            ("Monthly Sales Trend", visualizations.get("monthly_sales")),
        )

        for chart_title, figure in chart_order:
            if figure is None:
                continue
            elements.append(Paragraph(chart_title, body_style))
            elements.append(self._pdf_figure_image(figure))
            elements.append(Spacer(1, 16))

        elements.append(Paragraph("Conclusion", heading_style))
        elements.append(Paragraph(self._build_conclusion(summary), body_style))

        doc.build(elements)
        return output_path

    def _pdf_key_value_table(self, rows):
        from reportlab.lib import colors
        from reportlab.platypus import Table, TableStyle

        data = [["Metric", "Value"]]
        data.extend([[str(label), self._format_table_value(value)] for label, value in rows])

        table = Table(data, hAlign="LEFT", colWidths=[220, 220], repeatRows=1)
        table.setStyle(self._pdf_table_style(colors))
        return table

    def _pdf_missing_values_table(self, missing_values, missing_percentage):
        from reportlab.lib import colors
        from reportlab.platypus import Table

        data = [["Column", "Missing Values", "Missing Percentage"]]

        for column_name in missing_values.index:
            data.append([
                str(column_name),
                self._format_table_value(missing_values.loc[column_name]),
                f"{missing_percentage.loc[column_name]:.2f}%",
            ])

        table = Table(data, hAlign="LEFT", colWidths=[220, 110, 130], repeatRows=1)
        table.setStyle(self._pdf_table_style(colors))
        return table

    def _pdf_data_table(self, data):
        from reportlab.lib import colors
        from reportlab.platypus import Table

        table_data = self._prepare_table_data(data)
        rows = [[str(column).title() for column in table_data.columns]]

        for _, row in table_data.iterrows():
            rows.append([self._format_table_value(value) for value in row])

        column_count = max(len(rows[0]), 1)
        available_width = 500
        col_widths = [available_width / column_count] * column_count

        table = Table(rows, hAlign="LEFT", colWidths=col_widths, repeatRows=1)
        table.setStyle(self._pdf_table_style(colors))
        return table

    def _pdf_figure_image(self, figure):
        from reportlab.lib.units import inch
        from reportlab.platypus import Image

        image_buffer = BytesIO()
        figure.savefig(image_buffer, format="png", dpi=180, bbox_inches="tight")
        image_buffer.seek(0)
        return Image(image_buffer, width=6.8 * inch, height=4.1 * inch)

    def _pdf_table_style(self, colors):
        from reportlab.platypus import TableStyle

        return TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#1F3A5F")),
            ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
            ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
            ("FONTSIZE", (0, 0), (-1, -1), 8),
            ("BOTTOMPADDING", (0, 0), (-1, 0), 8),
            ("TOPPADDING", (0, 0), (-1, -1), 5),
            ("BOTTOMPADDING", (0, 1), (-1, -1), 5),
            ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#D1D5DB")),
            ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#F9FAFB")]),
            ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ])

    def _prepare_table_data(self, data):
        if hasattr(data, "to_frame") and not hasattr(data, "columns"):
            data = data.to_frame()

        table_data = data.copy()

        if hasattr(table_data, "reset_index"):
            table_data = table_data.reset_index()

        return table_data

    def _format_memory(self, bytes_used):
        value = float(bytes_used)

        for unit in ("B", "KB", "MB", "GB"):
            if value < 1024 or unit == "GB":
                return f"{value:.2f} {unit}"
            value /= 1024

    def _format_table_value(self, value):
        if isinstance(value, float):
            return f"{value:,.2f}"
        return str(value)

    def _build_conclusion(self, summary):
        dataset_info = summary["dataset_information"]
        data_quality = summary["data_quality"]
        sales = summary["sales"]

        top_category = "N/A"
        top_categories = sales["top_5_categories"]

        if len(top_categories.index) > 0:
            top_category = str(top_categories.index[0])

        return (
            "This report summarizes the uploaded retail sales dataset with "
            f"{dataset_info['total_rows']} rows and {dataset_info['total_columns']} columns. "
            f"The dataset contains {data_quality['duplicate_count']} duplicate rows, and the "
            "missing values summary highlights the completeness of each column. "
            f"Sales analysis indicates that {top_category} is the leading category by revenue, "
            f"with a total quantity sold of {sales['total_quantity_sold']}. Payment and time-based "
            "analysis provide additional context for revenue patterns and operational trends."
        )
