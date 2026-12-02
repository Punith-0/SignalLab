from html.parser import HTMLParser
from pathlib import Path
from tempfile import TemporaryDirectory
import hashlib
import importlib.resources
import sys

import numpy as np
import signallab_rl as lab
from matplotlib import pyplot as plt


assert Path(lab.__file__).is_relative_to(Path(sys.prefix)), 'Imported code did not come from the test environment'
assert len(lab.__all__) == 17
assert lab.project_info()['author'] == 'Punith Dewangan'
assert lab.bengaluru_traffic_joke(seed=7) == lab.bengaluru_traffic_joke(seed=7)
assert lab.queue_bin(0) == 0 and lab.queue_bin(10) == 4
assert len(lab.available_themes()) == 4 and len(lab.traffic_presets()) == 6

run = lab.simulate(**lab.traffic_presets()['ns_rush'])
assert len(run['fixed']) == len(run['adaptive']) == 200
assert lab.evaluate()['episodes'] == 50
assert lab.summarize_trace(run['adaptive']) == run['summary']['adaptive']
assert len(lab.trace_to_csv(run['adaptive']).splitlines()) == 201
assert lab.policy_choice(2, 4, green='ew')['action'] == 'keep'

table = lab.load_q_table()
assert table.shape == (5, 5, 2, 2)
states = list(np.ndindex(table.shape[:3]))
labels = table.reshape(-1, 2).argmax(axis=1)
fingerprint = hashlib.sha256(table.tobytes()).hexdigest()
for name, info in lab.available_policy_models().items():
    model = lab.load_policy_model(name)
    assert info['q_table_sha256'] == fingerprint
    assert np.mean(model.predict(states) == labels) == info['agreement']
    compared = lab.simulate_with_model(model, **lab.traffic_presets()['ns_rush'])
    assert [frame['arrivals'] for frame in compared['fixed']] == [frame['arrivals'] for frame in compared['adaptive']]
    if name in ('decision_tree', 'q_learning'):
        assert compared['summary'] == run['summary']

with TemporaryDirectory() as temp:
    for renderer in (lab.plot_q_table, lab.render_q_table_image):
        target = Path(temp) / (renderer.__name__ + '.png')
        fig = renderer(table, path=target)
        assert target.read_bytes().startswith(b'\x89PNG\r\n\x1a\n')
        plt.close(fig)

app = lab.build_simulator(theme='midnight', preset='ew_rush')
with app.test_client() as browser:
    response = browser.get('/')
    assert response.status_code == 200 and b'Punith Dewangan' in response.data
    assert b'data-theme="midnight"' in response.data
    assert browser.get('/?p_ns=1.5').status_code == 400
    assert len(browser.get('/?download=adaptive').data.splitlines()) == 201

print(f'All 17 public APIs passed from an installed wheel on Python {sys.version.split()[0]}.')
