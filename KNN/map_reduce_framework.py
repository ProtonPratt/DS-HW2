# map_reduce_framework.py

import os
import shutil
from collections import defaultdict
from multiprocessing import Pool, cpu_count
import glob
import json

class MapReduce:
    def __init__(self, map_func, reduce_func, num_mappers=None, num_reducers=None):
        """
        Initializes the MapReduce framework.

        Args:
            map_func: The user-defined map function.
            reduce_func: The user-defined reduce function.
            num_mappers (int): The number of mapper processes to use. Defaults to CPU count.
            num_reducers (int): The number of reducer processes to use. Defaults to CPU count.
        """
        self.map_func = map_func
        self.reduce_func = reduce_func
        self.num_mappers = num_mappers or cpu_count()
        self.num_reducers = num_reducers or cpu_count()
        self.temp_dir = "mrf_temp"
        self.output_dir = "mrf_output"

    def partition(self, mapped_data):
        """
        Partitions the mapper output for the reducers based on a hash of the key.
        """
        partitions = [[] for _ in range(self.num_reducers)]
        for key, value in mapped_data:
            reducer_index = hash(key) % self.num_reducers
            partitions[reducer_index].append((key, value))
        return partitions

    def run(self, input_files, output_dir="mrf_output"):
        """
        Executes the full MapReduce job: Map -> Shuffle & Sort -> Reduce.
        """
        self.output_dir = output_dir
        self._setup_directories()

        # =========== MAP PHASE ===========
        print(f"Starting Map phase with {self.num_mappers} mappers...")
        with Pool(self.num_mappers) as pool:
            # Each file is treated as an input split for a mapper.
            pool.map(self._mapper_task, enumerate(input_files))
        print("Map phase completed.")

        # =========== SHUFFLE AND SORT PHASE ===========
        print("Starting Shuffle and Sort phase...")
        shuffled_data = self._shuffle_and_sort()
        print("Shuffle and Sort phase completed.")
        
        # =========== REDUCE PHASE ===========
        print(f"Starting Reduce phase with {self.num_reducers} reducers...")
        with Pool(self.num_reducers) as pool:
            pool.map(self._reducer_task, shuffled_data.items())
        print("Reduce phase completed.")

        print(f"Job finished. Output is in '{self.output_dir}'.")
        self._cleanup()

    def _setup_directories(self):
        """Creates temporary and output directories."""
        if os.path.exists(self.temp_dir):
            shutil.rmtree(self.temp_dir)
        os.makedirs(self.temp_dir)
        
        if os.path.exists(self.output_dir):
            shutil.rmtree(self.output_dir)
        os.makedirs(self.output_dir)

    def _mapper_task(self, args):
        """
        A single mapper's task: read file, map, partition, and write to temp files.
        """
        mapper_id, input_file = args
        print(f"  Mapper {mapper_id} processing {input_file}...")
        with open(input_file, 'r') as f:
            content = f.readlines()
        
        mapped_data = self.map_func(input_file, content)
        partitions = self.partition(mapped_data)
        
        for reducer_id, data in enumerate(partitions):
            temp_file = os.path.join(self.temp_dir, f"mapper_{mapper_id}_reducer_{reducer_id}.tmp")
            with open(temp_file, 'w') as f:
                for key, value in data:
                    f.write(json.dumps({'key': key, 'value': value}) + '\n')

    def _shuffle_and_sort(self):
        """
        Groups and sorts intermediate files for each reducer.
        """
        shuffled_data = defaultdict(list)
        intermediate_files = glob.glob(os.path.join(self.temp_dir, "*.tmp"))
        
        for filename in intermediate_files:
            reducer_id = int(filename.split("_")[-1].split('.')[0])
            with open(filename, 'r') as f:
                for line in f:
                    record = json.loads(line)
                    shuffled_data[reducer_id].append((record['key'], record['value']))

        for reducer_id in shuffled_data:
            shuffled_data[reducer_id].sort(key=lambda x: x[0])
        return shuffled_data

    def _reducer_task(self, args):
        """
        A single reducer's task: process sorted data, reduce, and write final output.
        """
        reducer_id, sorted_data = args
        print(f"  Reducer {reducer_id} processing...")
        output_file = os.path.join(self.output_dir, f"part-{reducer_id:05d}")
        with open(output_file, 'w') as f:
            current_key = None
            values = []
            for key, value in sorted_data:
                if key != current_key and current_key is not None:
                    for out_key, out_val in self.reduce_func(current_key, values):
                        f.write(f"{out_key}\t{out_val}\n")
                    values = []
                current_key = key
                values.append(value)
            
            if current_key is not None:
                for out_key, out_val in self.reduce_func(current_key, values):
                    f.write(f"{out_key}\t{out_val}\n")

    def _cleanup(self):
        """Removes the temporary directory."""
        shutil.rmtree(self.temp_dir)