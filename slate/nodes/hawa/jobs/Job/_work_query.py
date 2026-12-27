def _work_query(self) -> None:
    import hawa.plugin as _plugin
    self.checkpoint(0)
    request = self.request['request']
    op = request['op']
    if op == 'data':
        import hawa.native_data as _nd
        value = _nd.save(SESSIONS[request['session']], request, self.checkpoint)
    elif op == 'field':
        import hawa.fields as _fields
        value = _fields.dispatch_field(request, SESSIONS.get(request.get('session')), self.checkpoint)
    elif op == 'export' and request.get('format') == 'csv':
        import hawa.exports as _exports
        value = _exports.export_csv(SESSIONS[request['session']], request, self.checkpoint)
    elif op == 'statistics':
        import hawa.flow_statistics as _fs
        value = _fs.analyze(request['manifest'], request['points'], request.get('start_time', 0.0), request.get('end_time'), self.checkpoint)
    elif op == 'boundary' and request['action'] == 'capture':
        import hawa.boundary_data as _bd
        value = _bd.capture(request['manifest'], request['case'], request['path'], self.checkpoint, request.get('start_time', 0.0), request.get('end_time'))
    else:
        self.take_device()
        value = _plugin.dispatch(request)
    with self.condition:
        if self.cancelled:
            raise Cancelled('Query cancelled')
        self.result = value
        self.state = 'completed'
