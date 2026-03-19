from calculator import average, percentage

def normalize(data):
    """Normalize list to 0-1 range."""
    if not data:
        return []
    min_val = min(data)
    max_val = max(data)
    if min_val == max_val:
        return [0.5] * len(data)
    return [(x - min_val) / (max_val - min_val) for x in data]

def moving_average(data, window):
    """Calculate moving average."""
    if window > len(data):
        raise ValueError("Window larger than data")
    result = []
    for i in range(len(data) - window + 1):
        result.append(average(data[i:i+window]))
    return result

def outlier_score(data):
    """Z-score based outlier detection."""
    if len(data) < 2:
        return [0.0] * len(data)
    mean = average(data)
    variance = average([(x - mean) ** 2 for x in data])
    std = variance ** 0.5
    if std == 0:
        return [0.0] * len(data)
    return [abs(x - mean) / std for x in data]

def percentile_rank(value, data):
    """What percentage of data is below value."""
    if not data:
        return 0.0
    below = sum(1 for x in data if x < value)
    return percentage(below, len(data))
