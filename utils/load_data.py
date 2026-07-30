import os
import pandas as pd

EXPECTED_COLUMNS = [
            "transaction id",
            "customer id",
            "category",
            "item",
            "price per unit",
            "quantity",
            "total spent",
            "payment method",
            "location",
            "transaction date",
            "discount applied"
        ]
class DataLoader():
        def load_dataset(self, file_path):

            extension = os.path.splitext(file_path)[1].lower()

            if extension == ".csv":

                df = pd.read_csv(file_path)

            elif extension in [".xlsx", ".xls"]:

                df = pd.read_excel(file_path)

            else:

                raise ValueError(

                    "Only CSV (.csv) and Excel (.xlsx, .xls) files are allowed."

                )

            # Standardize column names

            df.columns = df.columns.str.strip().str.lower()

            # Validate dataset format

            if set(df.columns) != set(EXPECTED_COLUMNS):

                raise ValueError(

                    "Invalid dataset format. Please upload a file with the required columns."

                )

            rows, columns = df.shape

            return df, rows, columns
               


        def clean_data(self, df):
            """
            Clean the dataset without changing its meaning.

            Cleaning steps:
            - Remove duplicate rows.
            - Standardize column names.
            - Remove leading/trailing whitespace from text columns.
            - Convert datetime columns to datetime where applicable.
            - Keep missing values unchanged.
            - Remove completely empty rows and columns.
            - Reset the DataFrame index.

            Parameters:
                df (pd.DataFrame): Input DataFrame.

            Returns:
                pd.DataFrame: Cleaned DataFrame.
            """

            # Create a copy to avoid modifying the original DataFrame
            cleaned_df = df.copy()

            # Remove duplicate rows
            cleaned_df = cleaned_df.drop_duplicates()

            # Remove completely empty rows
            cleaned_df = cleaned_df.dropna(how="all")

            # Remove completely empty columns
            cleaned_df = cleaned_df.dropna(axis=1, how="all")

            # Standardize column names
            cleaned_df.columns = (
                cleaned_df.columns
                .str.strip()
                .str.lower()
                .str.replace(" ", "_", regex=False)
            )

            # Remove leading/trailing whitespace from text columns
            object_columns = cleaned_df.select_dtypes(include=["object"]).columns

            for column in object_columns:
                cleaned_df[column] = cleaned_df[column].apply(
                    lambda value: value.strip() if isinstance(value, str) else value
                )

            # Convert object columns to datetime where applicable
            for column in object_columns:
                if "date" not in column.lower():
                    continue
                try:
                    converted = pd.to_datetime(
                        cleaned_df[column],
                        format="mixed",
                        dayfirst=True,
                        errors="coerce",
                        
                    )

                    # Convert only if most non-null values are valid dates
                    original_non_null = cleaned_df[column].notna().sum()
                    converted_non_null = converted.notna().sum()

                    if (
                        original_non_null > 0
                        and converted_non_null / original_non_null >= 0.8
                    ):
                        cleaned_df[column] = converted

                except Exception:
                    pass

            # Keep missing values unchanged

            # Reset index
            cleaned_df.reset_index(drop=True, inplace=True)

            return cleaned_df