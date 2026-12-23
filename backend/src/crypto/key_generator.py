import uuid

def generate_determined_key(seed: str, prefix="", suffix="") -> str:
    return prefix + str(uuid.uuid5(uuid.NAMESPACE_DNS, seed)) + suffix

