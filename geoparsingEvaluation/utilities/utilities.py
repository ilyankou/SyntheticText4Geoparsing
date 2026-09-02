import ipywidgets as widgets
import glob
import os


def config_ui(config_dir):
    """
    Create a dropdown widget for configuration file selection.
    
    Args:
        config_dir (str): Path to the directory containing configuration files
        
    Returns:
        widgets.Dropdown: A dropdown widget with config file options
    """
    # Find all yml files in the configuration directory
    config_files = glob.glob(os.path.join(config_dir, '*.yml'))
    
    # Extract just the file names for display
    config_names = [os.path.basename(f) for f in config_files]
    
    # Create a dropdown using the available config_names and config_files
    config_dropdown = widgets.Dropdown(
        options=list(zip(config_names, config_files)),
        description='Config:',
        disabled=False,
    )
    
    return config_dropdown


def debug_ui(default_debug=False):
    """
    Create a toggle button for debug mode with dynamic color updates.
    
    Args:
        default_debug (bool): Default state for debug mode
        
    Returns:
        tuple: (debug_toggle widget, debug state variable)
    """
    # Add a toggle button to enable/disable debug mode
    debug_toggle = widgets.ToggleButton(
        value=default_debug,
        description='Debug',
        disabled=False,
        button_style='success' if default_debug else 'danger',  # green if on, red if off
        tooltip='Enable debug mode',
        icon='bug'
    )
    
    def update_toggle_color(change):
        """Update button color based on toggle state"""
        debug_toggle.button_style = 'success' if change['new'] else 'danger'
    
    debug_toggle.observe(update_toggle_color, names='value')
    
    # Link the toggle button value to a variable
    debug = debug_toggle.value
    
    def on_debug_change(change):
        """Update debug variable when toggle changes"""
        nonlocal debug
        debug = change['new']
    
    debug_toggle.observe(on_debug_change, names='value')
    
    return debug_toggle, debug
