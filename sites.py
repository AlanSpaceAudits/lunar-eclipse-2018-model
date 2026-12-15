"""Cameras, instants and landmarks shared by both models."""
T0, TN = '2018-07-27T20:21:45Z', '2018-07-27T20:48:39Z'
SITES = {'Réunion': (-21.34, 55.48, T0), 'Al Sadeem': (24.21, 54.68, T0), 'Perth': (-32.01, 116.14, T0), 'Johannesburg': (-26.20, 28.05, T0),
         'Kazan': (55.79, 49.12, T0), 'Hong Kong': (22.30, 114.17, T0), 'Norway': (66.0, 12.3, TN)}
FOOTAGE = {'Santorini 20:01': (36.39, 25.46, '2018-07-27T20:01:00Z'), 'Perth 20:17': (-32.01, 116.14, '2018-07-27T20:17:00Z'), 'Johannesburg 20:50': (-26.20, 28.05, '2018-07-27T20:50:30Z')}
NASA23 = {'Tokyo': (35.68, 139.69, '2023-03-07T10:00:00Z'), 'Houston': (29.76, -95.37, '2023-03-07T10:00:00Z')}
BOARD = {'Réunion': -149.1, 'Al Sadeem': 13.4, 'Perth': 131.8, 'Johannesburg': -95.3, 'Kazan': 11.3, 'Hong Kong': 72.0, 'Norway': 1.3}
# selenographic latitude, east longitude (IAU Gazetteer)
LM = {'Mare Crisium': (17.0, 59.1), 'Tycho': (-43.3, -11.36), 'Copernicus': (9.62, -20.08), 'Plato': (51.6, -9.4)}
VIDEO_ERR = 126.0   # clockwise turn of the landmark layer measured in the video's AutoCAD frames (cad.py)
wrap = lambda x: (x + 180) % 360 - 180
