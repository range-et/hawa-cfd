@property
def grid(self) -> Any:
    return torch.meshgrid(*(torch.arange(n, device=self.context.device, dtype=self.context.dtype) * self.spec['dx'] for n in self.resolution), indexing='ij')
