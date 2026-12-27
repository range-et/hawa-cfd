protected string LocalPath(string path) {
    if(System.IO.Path.IsPathRooted(path))return System.IO.Path.GetFullPath(path);
    var document=OnPingDocument()?.FilePath;
    if(string.IsNullOrEmpty(document))throw new ArgumentException("Save the definition before using relative file paths");
    return System.IO.Path.GetFullPath(System.IO.Path.Combine(System.IO.Path.GetDirectoryName(document)!,path));
}
