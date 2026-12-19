"""Group/identity separation assertions extracted as portable validation utilities.

These functions validate existing assignments; they never create/change splits.
"""
def require_disjoint(partitions, keys=('id', 'group_id')):
    names = list(partitions)
    for key in keys:
        values = {}
        for name, rows in partitions.items():
            if any(key not in row or row[key] in ('', None) for row in rows):
                raise ValueError(f'{name}: missing {key}')
            values[name] = {row[key] for row in rows}
        for i, left in enumerate(names):
            for right in names[i+1:]:
                if values[left] & values[right]:
                    raise ValueError(f'{key}: cross-partition overlap')
    return True

def require_training_subset(training, subset, key='id'):
    if not {row[key] for row in subset} <= {row[key] for row in training}:
        raise ValueError('Balanced subset contains non-training rows')
    return True
