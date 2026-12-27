private static DropDown Choice(params string[] values) => new()
{
    DataStore = values,
    Width = 150
};
