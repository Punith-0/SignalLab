import hashlib
import json
from pathlib import Path

import numpy as np
from sklearn.linear_model import LinearRegression, LogisticRegression
from sklearn.tree import DecisionTreeClassifier

package = Path(__file__).resolve().parents[1] / 'src/signallab_rl'
table = np.load(package / 'original/q_table.npy', allow_pickle=False)
states = np.array(list(np.ndindex(table.shape[:3])))
q_values = table.reshape(-1, 2)
actions = q_values.argmax(axis=1)
models = {}

logistic = LogisticRegression(random_state=42).fit(states, actions)
models['logistic'] = dict(kind='logistic', coefficients=logistic.coef_[0].tolist(),
                          intercept=float(logistic.intercept_[0]),
                          agreement=float(np.mean(logistic.predict(states) == actions)))

linear = LinearRegression().fit(states, q_values)
models['linear_q'] = dict(kind='linear_q', coefficients=linear.coef_.tolist(),
                          intercept=linear.intercept_.tolist(),
                          agreement=float(np.mean(linear.predict(states).argmax(axis=1) == actions)))

tree = DecisionTreeClassifier(random_state=42).fit(states, actions)
structure = tree.tree_
models['decision_tree'] = dict(kind='decision_tree', left=structure.children_left.tolist(),
                              right=structure.children_right.tolist(), feature=structure.feature.tolist(),
                              threshold=structure.threshold.tolist(), label=tree.classes_[structure.value[:, 0].argmax(axis=1)].tolist(),
                              agreement=float(np.mean(tree.predict(states) == actions)))

payload = dict(q_table_sha256=hashlib.sha256(table.tobytes()).hexdigest(), states=len(states), models=models)
(package / 'policy_models.json').write_text(json.dumps(payload, indent=2) + '\n', encoding='utf-8')
