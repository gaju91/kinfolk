from kinfolk.config.sources import load_sources


def test_default_sources_load():
    config = load_sources()
    assert len(config.sources) == 5
