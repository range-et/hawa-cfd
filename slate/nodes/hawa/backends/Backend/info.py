def info(self) -> Dict[str, Any]:
    return {
        'requested': self.requested,
        'selected': str(self.device),
        'torch': torch.__version__,
        'cuda_available': torch.cuda.is_available(),
        'mps_available': torch.backends.mps.is_available(),
        'notes': self.notes
    }
