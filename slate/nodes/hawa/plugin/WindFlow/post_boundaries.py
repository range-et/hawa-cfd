@property
def post_boundaries(self) -> Any:
    if self.spec.get('boundary_set'):
        return [lt.BounceBackBoundary(self.solid)]
    types = self.spec.get('boundaries', ['inlet', 'outlet', 'periodic', 'periodic', 'wall', 'slip'])
    result = []
    for face, kind in enumerate(types):
        if kind == 'periodic':
            continue
        axis, side = face // 2, face % 2
        mask = self.context.zero_tensor(self.resolution, dtype=torch.bool)
        index = [slice(None)] * 3
        index[axis] = -1 if side else 0
        mask[tuple(index)] = True
        if kind == 'inlet':
            if self.spec.get('boundary_field'):
                from hawa.boundary_data import FieldInlet
                result.append(FieldInlet(self, mask))
            else:
                result.append(lt.EquilibriumBoundaryPU(self.context, self, mask, [self.spec['speed'], 0, 0]))
        elif kind == 'outlet':
            result.append(ExtrapolationOutlet(self))
        elif kind == 'slip':
            result.append(SlipBoundary(self, mask, axis))
        else:
            result.append(lt.BounceBackBoundary(mask))
    result.append(lt.BounceBackBoundary(self.solid))
    return result
