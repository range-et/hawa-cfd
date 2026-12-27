private static void Redraw(CaseState c, string origin) => RhinoDoc.FromRuntimeSerialNumber(c.Document)?.Views.Redraw();
