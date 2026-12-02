# Windows Forms database sample archive

This is an archived learning sample. WindowsFormsApp2 targets .NET Core 3.1,
which is out of support. Keep this code out of production deployments.

The sample takes its database connection string from the
`WINDOWSFORMS_SQL_CONNECTION_STRING` environment variable. It stops before
opening a database connection if the variable is empty.

The SQL client package was updated to version 4.8.6 during archiving.
