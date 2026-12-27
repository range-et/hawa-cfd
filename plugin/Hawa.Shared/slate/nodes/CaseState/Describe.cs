public JsonObject Describe() => new() {
    ["id"] = Id.ToString(), ["version"] = Version, ["revision"] = Revision, ["generation"] = Generation,
    ["run_revision"] = RunRevision, ["result_revision"] = ResultRevision, ["result_version"] = ResultVersion,
    ["result_steps"] = Result?.Steps, ["result_time_seconds"] = Result?.PhysicalTime, ["result_field"] = Result?.Field, ["state"] = State, ["steps"] = Steps,
    ["session"] = Session, ["job"] = Job, ["error"] = Error, ["view_error"] = ViewError,
    ["imported_source"] = ImportedSource, ["data_state"] = DataState, ["data_error"] = DataError, ["data_job"] = DataJob, ["data_result"] = DataResult,
    ["export_state"] = ExportState, ["export_error"] = ExportError, ["export_job"] = ExportJob, ["export_result"] = ExportResult,
    ["geometry_error"] = GeometryError, ["fault_area"] = Fault?.Area, ["retryable"] = Fault?.Retryable,
    ["settings"] = Settings(), ["linked"] = BindingOwner != null, ["outdated"] = Outdated
};
