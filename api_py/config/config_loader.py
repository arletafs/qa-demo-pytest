import os

# Explicit imports with aliasing to handle different target-site configurations
if os.getenv('MY_APP_ENV') == 'seez_dev':
    from . import seez_dev_config as config
elif os.getenv('MY_APP_ENV') == 'starmark_dev':
    from . import starmark_dev_config as config
elif os.getenv('MY_APP_ENV') == 'bag_dev':
    from . import bag_dev_config as config
elif os.getenv('MY_APP_ENV') == 'terminalen_dev':
    from . import terminalen_dev_config as config
elif os.getenv('MY_APP_ENV') == 'aam_dev':
    from . import aam_dev_config as config
elif os.getenv('MY_APP_ENV') == 'barchetti_dev':
    from . import barchetti_dev_config as config
elif os.getenv('MY_APP_ENV') == 'seez_demo':
    from . import seez_demo_config as config
elif os.getenv('MY_APP_ENV') == 'starmark_demo':
    from . import starmark_demo_config as config
elif os.getenv('MY_APP_ENV') == 'bag_demo':
    from . import bag_demo_config as config
elif os.getenv('MY_APP_ENV') == 'terminalen_demo':
    from . import terminalen_demo_config as config
elif os.getenv('MY_APP_ENV') == 'aam_demo':
    from . import aam_demo_config as config
elif os.getenv('MY_APP_ENV') == 'barchetti_demo':
    from . import barchetti_demo_config as config
elif os.getenv('MY_APP_ENV') == 'karvil_demo':
    from . import karvil_demo_config as config
elif os.getenv('MY_APP_ENV') == 'dev':
    from . import dev_config as config
elif os.getenv('MY_APP_ENV') == 'demo':
    from . import demo_config as config
else:
    from . import starmark_dev_config as config