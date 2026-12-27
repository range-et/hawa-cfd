internal JsonObject? ImportedSourceData, DataRequest, DataResultData;
public bool DataPlaceholder => ImportedSourceData?["placeholder"]?.GetValue<bool>() == true;
public bool Imported => ImportedSourceData != null;
public JsonObject? ImportedSource => Copy(ImportedSourceData);
public string DataState { get; internal set; } = "idle";
public string DataError { get; internal set; } = "";
public string? DataJob { get; internal set; }
public JsonObject? DataResult => Copy(DataResultData);
public string ExportState { get; internal set; } = "idle";
public string ExportError { get; internal set; } = "";
public string? ExportJob { get; internal set; }
internal JsonObject? ExportRequest, ExportResultData;
public JsonObject? ExportResult => Copy(ExportResultData);
public uint Document { get; internal init; }
public Guid Id { get; internal set; } = Guid.NewGuid();
public long Version { get; internal set; }
public long Revision { get; internal set; }
public long Generation { get; internal set; }
public long ResultVersion { get; internal set; }
public double Speed { get; internal set; } = 1;
public double Cell { get; internal set; } = .5;
public double Width { get; internal set; } = 1;
public int Target { get; internal set; } = 200;
public string Device { get; internal set; } = "cpu";
public string Field { get; internal set; } = "speed";
internal JsonObject SetupData = NativeSettings.DefaultSetup(), ViewData = NativeSettings.DefaultView();
public JsonObject Setup => Copy(SetupData)!;
public JsonObject View => Copy(ViewData)!;
public bool HasInterpolatedWalls => ResultSpecData?["wall_links"] is JsonArray links && links.Count>0;
public bool SelectedGeometry => !Imported && SetupData["mode"]!.GetValue<string>() == "selected";
internal Task<JsonObject>? Preparation;
internal CancellationTokenSource? PreparationCancel;
public string GeometryError { get; internal set; } = "";
public string State { get; internal set; } = "idle";
public string Error { get; internal set; } = "";
public CaseFault? Fault { get; internal set; }
public string ViewError { get; internal set; } = "";
public string? Job { get; internal set; }
public string? Session { get; internal set; }
public string? Query { get; internal set; }
public int Steps { get; internal set; }
public long RunRevision { get; internal set; } = -1;
public long ResultRevision => Result?.Revision ?? -1;
public ResultStamp? Result { get; internal set; }
public bool StartWhenReady { get; internal set; }
public bool PauseRequested { get; internal set; }
internal bool JobQueued;
internal JsonObject? SpecData, SliceData, StatusData, ResultSpecData;
public JsonObject? Spec => Copy(SpecData);
public JsonObject? Slice => Copy(SliceData);
public JsonObject? Status => Copy(StatusData);
public JsonObject? ResultSpec => Copy(ResultSpecData);
internal Rhino.UnitSystem ModelUnits;
internal int SliceSteps = -1;
internal int ViewFailures;
internal ResultStamp? QueryStamp;
internal DateTime LastQuery;
internal HashSet<string> DrivenKeys = new();
public IReadOnlyCollection<string> Driven => Array.AsReadOnly(DrivenKeys.ToArray());
public Guid? BindingOwner { get; internal set; }
public Guid? BindingLease { get; internal set; }
internal Dictionary<string, int> BindingPrecision = new();
public bool Outdated => Result != null && (Result.CaseId != Id || Result.Revision != Revision || Result.Generation != Generation || Result.Field != Field);
