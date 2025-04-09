from setuptools import setup, find_packages

setup(
    name='remoterocketship-crawler',
    version='0.3',
    description='A high-performance, asynchronous web crawler for extracting job listings from remoterocketship.com',
    author='Aaron Landis',
    author_email='aaron@tek.cat',
    packages=find_packages(where='src'),
    package_dir={'': 'src'},
    entry_points={
        'console_scripts': [
            'rrc=rrc.rrc:main',
        ],
    },
)
