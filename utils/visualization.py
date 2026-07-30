import pandas as pd
import matplotlib.pyplot as plt


class DataVisualization:

    def revenue_by_category(self, df):
        """
        Horizontal Bar Chart:
        Total Revenue by Category
        """

        revenue = (
            df.groupby("category")["total spent"]
              .sum()
              .sort_values(ascending=False)
        )

        fig, ax = plt.subplots(figsize=(10, 6))

        revenue.plot(kind="barh", ax=ax)

        ax.set_title("Total Revenue by Category")
        ax.set_xlabel("Revenue")
        ax.set_ylabel("Category")

        fig.tight_layout()
        return fig


    def transaction_by_payment_method(self, df):
        """
        Pie Chart:
        Transactions by Payment Method
        """

        payment = (
            df.groupby("payment method")
              .size()
              .sort_values(ascending=False)
        )

        fig, ax = plt.subplots(figsize=(7, 7))

        payment.plot(
            kind="pie",
            autopct="%1.1f%%",
            startangle=90,
            ax=ax
        )

        ax.set_title("Transactions by Payment Method")
        ax.set_ylabel("")

        fig.tight_layout()
        return fig


    def monthly_sales(self, df):
        """
        Line Chart:
        Monthly Sales (All Years Combined)
        """

        df["transaction date"] = pd.to_datetime(df["transaction date"],
                                                format="mixed",
                                                dayfirst=True,
                                                errors="coerce")

        # Remove invalid dates before extracting the month

        df = df.dropna(subset=["transaction date"])
        
        df["month"] = pd.Categorical(
            df["transaction date"].dt.month_name(),
            categories=[
                "January", "February", "March", "April",
                "May", "June", "July", "August",
                "September", "October", "November", "December"
            ],
            ordered=True
        )

        monthly_sales = (
            df.groupby("month")["total spent"]
              .sum()
        )

        fig, ax = plt.subplots(figsize=(10, 5))

        monthly_sales.plot(
            kind="line",
            marker="o",
            linewidth=2,
            ax=ax
        )

        ax.set_title("Monthly Sales Trend")
        ax.set_xlabel("Month")
        ax.set_ylabel("Revenue")

        ax.grid(True)

        fig.tight_layout()
        return fig
