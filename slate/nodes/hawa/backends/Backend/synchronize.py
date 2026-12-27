def synchronize(self) -> None:
    if self.device.type == 'cuda':
        torch.cuda.synchronize(self.device)
    elif self.device.type == 'mps':
        torch.mps.synchronize()
    return None
