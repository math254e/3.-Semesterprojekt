from pathlib import Path

from setuptools import find_packages, setup

package_name = 'rb3_package'
shared_protocol_path = Path(__file__).resolve().parents[3] / 'shared' / 'protocol'

if not (shared_protocol_path / '__init__.py').is_file():
    raise FileNotFoundError(f'Shared protocol package not found at {shared_protocol_path}')

packages = find_packages(exclude=['test'])
# Install the shared source as part of rb3_package, without maintaining a copy.
packages.extend(
    package
    for package in find_packages(
        where=str(shared_protocol_path.parent),
        include=['protocol', 'protocol.*'],
    )
    if package not in packages
)

setup(
    name=package_name,
    version='0.1.0',
    packages=packages,
    package_dir={'protocol': str(shared_protocol_path)},
    data_files=[
        ('share/ament_index/resource_index/packages',
            ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
    ],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='AlexanderKamuk, Bosssebastian, JakobFMoeller, Math254e, spnrnav',
    maintainer_email='alkam25@student.sdu.dk, sejun25@student.sdu.dk, jakmo25@student.sdu.dk, mtoft24@student.sdu.dk, anmil25@student.sdu.dk',
    description='ROS 2 package for the RB3 robot application and waypoint protocol decoder.',
    entry_points={
        'console_scripts': [
            'rb3_node = rb3_package.rb3_node:main',
            'movement = rb3_package.movement:main'
        ],
    },
)
