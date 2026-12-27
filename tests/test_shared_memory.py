"""Independent spawned process observes actual named shared memory."""
from multiprocessing import get_context, shared_memory
import numpy as np

def child_writer(name):
    attached = shared_memory.SharedMemory(name=name)
    try:
        values = np.ndarray((4,), dtype=np.int64, buffer=attached.buf)
        assert values.tolist() == [42,0,0,0]
        values[1] = 23
        del values
    finally:
        attached.close()

def test_named_memory_spawn():
    owner = shared_memory.SharedMemory(create=True,size=4*np.dtype(np.int64).itemsize)
    try:
        values = np.ndarray((4,),dtype=np.int64,buffer=owner.buf)
        values[:] = (42,0,0,0)
        child = get_context("spawn").Process(target=child_writer,args=(owner.name,))
        child.start()
        child.join(timeout=20)
        if child.is_alive():
            child.terminate()
            child.join()
            raise AssertionError("spawned process timed out")
        assert child.exitcode == 0
        assert values.tolist() == [42,23,0,0]
        del values
    finally:
        owner.close()
        owner.unlink()
