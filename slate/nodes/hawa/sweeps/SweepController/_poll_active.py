def _poll_active(self) -> None:
    try:
        reply = self._executor.poll(self._handle)
        if not isinstance(reply, dict):
            raise ValueError('Poll reply must be a dictionary')
        identity = CallbackIdentity.model_validate({k: reply[k] for k in ('candidate_id', 'generation')})
        candidate = self._candidates[self._active]
        if identity.candidate_id != candidate['candidate_id'] or identity.generation != self.generation:
            return
        Poll.model_validate(reply)
        state = reply['state']
        if state == 'completed':
            state, reason = _completed_result(reply.get('result'), candidate, self.generation)
            self._terminal(state, reason, reply['result'])
        elif state in ('failed', 'cancelled', 'rejected'):
            self._terminal(state, reply.get('reason') or 'Executor ' + state)
        else:
            self._records[self._active]['state'] = state
            self._records[self._active]['reason'] = reply.get('reason', '')
    except Exception as exc:
        self._terminal('failed', 'poll/result failed: ' + str(exc), cancel=True)
