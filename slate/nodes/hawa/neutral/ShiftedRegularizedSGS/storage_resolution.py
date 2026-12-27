def storage_resolution(self, flow: Any, fluid: Any = None) -> Dict[str, Any]:
    with torch.no_grad():
        _, eq, pi, delta, neq = self._relaxation_state(flow)
        info = torch.finfo(flow.f.dtype)
        update = neq.abs().amax(0)
        floor = (eq - neq).abs().amax(0) * (info.eps / 2)
        scale = torch.where(update > 0, update / floor.clamp_min(info.tiny), torch.zeros_like(update))
        stress = (pi * pi).sum((0, 1))
        if fluid is not None:
            stress = stress * fluid
        def share(weight, increment):
            total = float(weight.sum().cpu())
            if not total > 0:
                return None
            resolved = _relaxed_fraction(increment) * scale >= STORAGE_RATIO
            return float((weight * resolved).sum().cpu()) / total
        qualified = flow.f.device.type == 'cpu'
        model = share(delta * stress, delta)
        molecular = share(self.margin * stress, torch.full_like(delta, self.margin))
        return {
            'policy': 'hawa-storage-dissipation-v2',
            'storage_dtype': str(flow.f.dtype).replace('torch.', ''),
            'unit_roundoff': info.eps / 2,
            'ratio_threshold': STORAGE_RATIO,
            'device': flow.f.device.type,
            'arithmetic_qualified': qualified,
            'model_resolved_share': model,
            'model_status': _storage_status(model, qualified),
            'molecular_resolved_share': molecular,
            'molecular_status': _storage_status(molecular, qualified),
            'scope': 'Storage representation of collision dissipation only; not accuracy or atmospheric validation'
        }
