class DataMigrationError(Exception):
    pass


class S3TransactionError(DataMigrationError):
    pass


class SQLTransactionError(DataMigrationError):
    pass
