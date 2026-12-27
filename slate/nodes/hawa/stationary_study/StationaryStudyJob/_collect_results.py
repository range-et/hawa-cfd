def _collect_results(self, entries: Any, executor: Any) -> None:
    self.checkpoint(self.steps)
    for key, entry in entries.items():
        self.checkpoint(self.steps)
        detail = executor.results(key, self.request['generation'])
        if detail is not None:
            frame = retain_frame(detail, entry)
            with self.condition:
                if frame is not None:
                    self.frames.add(frame['frame'])
                detail.update(frame=frame, geometry=entry['geometry'])
                self.details[key] = detail
                record = next(r for r in self.progress['records'] if r['candidate']['candidate_id'] == key)
                if record['state'] == 'completed':
                    record['CM'] = detail['summary']['bodies'][0]['mean']['Cm']
