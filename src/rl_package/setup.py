from distutils.core import setup
from catkin_pkg.python_setup import generate_distutils_setup

d = generate_distutils_setup(
    py_modules=['moveit_ar3_env'],
    package_dir={'': 'src'},
)

setup(**d)
