"""
FFmpeg 媒体编辑器主入口
"""
import sys
import os
import importlib.util

# 修复打包后的导入路径
if getattr(sys, 'frozen', False):
    # 如果是打包后的应用（py2app）
    app_dir = os.path.dirname(sys.executable)
    resources_dir = os.path.abspath(os.path.join(app_dir, '..', 'Resources'))
    
    # 添加多个可能的路径（按优先级排序）
    possible_paths = [
        os.path.join(resources_dir, 'lib', 'python3.12'),
        os.path.join(resources_dir, 'lib'),
        resources_dir,
    ]
    
    for path in possible_paths:
        if os.path.exists(path):
            abs_path = os.path.abspath(path)
            if abs_path not in sys.path:
                sys.path.insert(0, abs_path)

# 在 frozen 模式下，需要手动设置包结构以支持相对导入
if getattr(sys, 'frozen', False):
    resources_dir = os.path.abspath(os.path.join(os.path.dirname(sys.executable), '..', 'Resources'))
    src_base = os.path.join(resources_dir, 'lib', 'python3.12', 'src')
    
    if os.path.exists(src_base):
        # 创建完整的包结构
        import types
        
        # 创建 src 包
        if 'src' not in sys.modules:
            src_module = types.ModuleType('src')
            src_module.__path__ = [src_base]
            src_module.__file__ = os.path.join(src_base, '__init__.py')
            sys.modules['src'] = src_module
        
        # 创建 src.core 包并加载其 __init__.py
        if 'src.core' not in sys.modules:
            core_module = types.ModuleType('src.core')
            core_module.__path__ = [os.path.join(src_base, 'core')]
            core_module.__file__ = os.path.join(src_base, 'core', '__init__.py')
            # 设置 __package__ 以支持相对导入
            core_module.__package__ = 'src.core'
            sys.modules['src.core'] = core_module
            
            # 先加载子模块，这样 __init__.py 中的相对导入才能工作
            for module_name in ['video', 'audio', 'image']:
                module_file = os.path.join(src_base, 'core', f'{module_name}.py')
                if os.path.exists(module_file):
                    full_name = f'src.core.{module_name}'
                    if full_name not in sys.modules:
                        spec = importlib.util.spec_from_file_location(full_name, module_file)
                        if spec and spec.loader:
                            sub_module = importlib.util.module_from_spec(spec)
                            sub_module.__package__ = 'src.core'
                            sys.modules[full_name] = sub_module
                            spec.loader.exec_module(sub_module)
            
            # 现在加载 core 模块的 __init__.py
            core_init_path = os.path.join(src_base, 'core', '__init__.py')
            if os.path.exists(core_init_path):
                spec = importlib.util.spec_from_file_location("src.core", core_init_path)
                if spec and spec.loader:
                    spec.loader.exec_module(core_module)
        
        # 创建 src.ui 包
        if 'src.ui' not in sys.modules:
            ui_module = types.ModuleType('src.ui')
            ui_module.__path__ = [os.path.join(src_base, 'ui')]
            ui_module.__file__ = os.path.join(src_base, 'ui', '__init__.py')
            ui_module.__package__ = 'src.ui'
            sys.modules['src.ui'] = ui_module
        
        # 创建 src.ui.components 包并加载所有组件
        if 'src.ui.components' not in sys.modules:
            components_module = types.ModuleType('src.ui.components')
            components_module.__path__ = [os.path.join(src_base, 'ui', 'components')]
            components_module.__file__ = os.path.join(src_base, 'ui', 'components', '__init__.py')
            components_module.__package__ = 'src.ui.components'
            sys.modules['src.ui.components'] = components_module
            
            # 加载所有组件模块
            components_dir = os.path.join(src_base, 'ui', 'components')
            if os.path.exists(components_dir):
                for filename in os.listdir(components_dir):
                    if filename.endswith('.py') and filename != '__init__.py':
                        module_name = filename[:-3]
                        full_name = f'src.ui.components.{module_name}'
                        if full_name not in sys.modules:
                            module_file = os.path.join(components_dir, filename)
                            spec = importlib.util.spec_from_file_location(full_name, module_file)
                            if spec and spec.loader:
                                sub_module = importlib.util.module_from_spec(spec)
                                sub_module.__package__ = 'src.ui.components'
                                sys.modules[full_name] = sub_module
                                spec.loader.exec_module(sub_module)
            
            # 加载 components 的 __init__.py
            components_init_path = os.path.join(src_base, 'ui', 'components', '__init__.py')
            if os.path.exists(components_init_path):
                spec = importlib.util.spec_from_file_location("src.ui.components", components_init_path)
                if spec and spec.loader:
                    spec.loader.exec_module(components_module)
        
        # 现在可以正常导入了
        from src.ui.main_window import main
    else:
        # 回退到正常导入
        from src.ui.main_window import main
else:
    # 正常开发模式
    from src.ui.main_window import main

if __name__ == "__main__":
    main()
