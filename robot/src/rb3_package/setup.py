from setuptools import find_packages, setup

package_name = 'rb3_package'

packages = find_packages(exclude=['test'])

packages = find_packages(exclude=['test'])

setup(
    name=package_name,
    version='0.1.0',
    packages=packages,
    data_files=[
        ('share/ament_index/resource_index/packages',
            ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
        (f'share/{package_name}/launch', ['launch/robot.launch.py']),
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
