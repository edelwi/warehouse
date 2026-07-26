from datetime import timedelta


class RetryPolicy:

    delays = (
        timedelta(seconds=1),
        timedelta(seconds=3),
        timedelta(seconds=10),
    )

    @classmethod
    def iter_delays(cls):
        yield from cls.delays
        
    @classmethod
    def attempts(cls) -> int:
        return len(cls.delays)