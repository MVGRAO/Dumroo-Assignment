import pandas as pd

class CSVProcessor:
    def __init__(self, file_path):
        self.file_path = file_path
        self.data = None

    def load_data(self):
        self.data = pd.read_csv(self.file_path)

    def apply_filters(self, filters):
        if self.data is not None:
            for column, value in filters.items():
                self.data = self.data[self.data[column] == value]
        return self.data

    def get_data(self):
        return self.data