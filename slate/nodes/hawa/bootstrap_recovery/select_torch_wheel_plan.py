def select_torch_wheel_plan(platform_name: Any, arch: Any, cuda_version: Any = None, torch_version: str = '2.8.0') -> Dict[str, Any]:
    plat = str(platform_name).lower()
    machine = str(arch).lower()
    
    if plat not in ('windows', 'win32', 'darwin', 'macos', 'linux'):
        raise ValueError('Unsupported platform: ' + plat)
    
    if plat in ('windows', 'win32'):
        if cuda_version is not None:
            if cuda_version not in ('cu128', 'cu126', 'cu124'):
                raise ValueError('Unsupported Windows CUDA tag')
            return {
                'platform': 'windows',
                'backend': 'cuda',
                'package': f'torch=={torch_version}+{cuda_version}',
                'index_url': f'https://download.pytorch.org/whl/{cuda_version}',
                'recovery_hint': 'Re-run bootstrap with --clean-cache if wheel download was interrupted.'
            }
        else:
            return {
                'platform': 'windows',
                'backend': 'cpu',
                'package': f'torch=={torch_version}',
                'index_url': 'https://download.pytorch.org/whl/cpu',
                'recovery_hint': 'Install NVIDIA driver + CUDA wheel tag (e.g. cu128) for GPU acceleration.'
            }
    
    if plat in ('darwin', 'macos'):
        backend = 'mps' if 'arm' in machine or 'aarch64' in machine else 'cpu'
        return {
            'platform': 'macos',
            'backend': backend,
            'package': f'torch=={torch_version}',
            'index_url': 'https://pypi.org/simple',
            'recovery_hint': 'MPS requires Apple Silicon macOS; CPU fallback is automatic on Intel.'
        }
    
    # linux
    if cuda_version is not None and cuda_version not in ('cu128', 'cu126', 'cu124'):
        raise ValueError('Unsupported Linux CUDA tag')
    
    backend = 'cuda' if cuda_version in ('cu128', 'cu126', 'cu124') else 'cpu'
    url = f'https://download.pytorch.org/whl/{cuda_version}' if backend == 'cuda' else 'https://download.pytorch.org/whl/cpu'
    pkg = f'torch=={torch_version}+{cuda_version}' if backend == 'cuda' else f'torch=={torch_version}+cpu'
    
    return {
        'platform': 'linux',
        'backend': backend,
        'package': pkg,
        'index_url': url,
        'recovery_hint': 'Verify wheel SHA-256 and retry with clean pip cache on interruption.'
    }
