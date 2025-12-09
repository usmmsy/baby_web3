import hashlib
import time
import requests


class Block:
    def __init__(self, data, previous_hash):
        self.timestamp = time.time()
        self.data = data
        self.previous_hash = previous_hash
        self.nonce = 0
        self.hash = self.calculate_hash()

    def calculate_hash(self):
        block_string = f"{self.timestamp}{self.data}{self.previous_hash}{self.nonce}".encode()
        return hashlib.sha256(block_string).hexdigest()
    
    def mine_block(self, difficulty):
        target = '0' * difficulty
        while self.hash[:difficulty] != target:
            self.nonce += 1
            self.hash = self.calculate_hash()

    def to_dict(self):
        return {
            'index': self.index, # We should probably track index now!
            'timestamp': self.timestamp,
            'data': self.data,
            'previous_hash': self.previous_hash,
            'hash': self.hash,
            'nonce': self.nonce
        }
    

# Simple Blockchain Implementation
# This implementation creates a basic blockchain with a genesis block and allows adding new blocks.
# Reference: https://en.wikipedia.org/wiki/Blockchain
class Blockchain:
    def __init__(self, difficulty=2):
        self.chain = [self.create_genesis_block()]
        self.difficulty = difficulty
        self.nodes = set()

    def convert_json_to_blocks(self, chain_data):
        new_chain = []
        for block_data in chain_data:
            # Reconstruct the block object
            block = Block(block_data['data'], block_data['previous_hash'])
            block.index = block_data.get('index', 0)
            block.timestamp = block_data['timestamp']
            block.hash = block_data['hash']
            block.nonce = block_data['nonce']
            new_chain.append(block)
        return new_chain

    def create_genesis_block(self):
        return Block("Genesis Block", "0")

    def get_latest_block(self):
        return self.chain[-1]

    def add_block(self, new_block):
        new_block.previous_hash = self.get_latest_block().hash
        new_block.mine_block(self.difficulty)
        self.chain.append(new_block)

    def is_chain_valid(self, chain_to_check=None):
        if chain_to_check is None:
            chain = self.chain
        else:
            chain = chain_to_check
        
        for i in range(1, len(chain)):
            current_block = chain[i]
            previous_block = chain[i - 1]

            if current_block.hash != current_block.calculate_hash():
                return False
            if current_block.previous_hash != previous_block.hash:
                return False
        return True
    
    def register_node(self, address):
        """
        Add a new node to the list of peers
        address: e.g. 'http://127.0.0.1:5001'
        """
        # A simple check to parse the URL would go here, 
        # but for now we just add the string.
        self.nodes.add(address)
    
    def resolve_conflicts(self):
        neighbors = self.nodes
        new_chain = None
        
        # We're only looking for chains longer than ours
        max_length = len(self.chain)

        for node in neighbors:
            try:
                # Ask the neighbor for their chain
                response = requests.get(f'{node}/chain')

                if response.status_code == 200:
                    length = response.json()['length']
                    chain_data = response.json()['chain']
                    # Convert chain_data from list of dicts to list of Block objects
                    chain_data = self.convert_json_to_blocks(chain_data)

                    # Check if their chain is longer AND valid
                    if length > max_length and self.is_chain_valid(chain_data):
                        max_length = length
                        new_chain = chain_data
            except:
                # If a node is dead, just ignore it
                continue

        # If we found a longer, valid chain, replace ours
        if new_chain:
            self.chain = new_chain
            return True

        return False


def main():
    # Create a new blockchain
    my_blockchain = Blockchain(difficulty=4)

    # Iteratively add n new blocks with some data
    n = 5  # Number of blocks to add
    for i in range(1, n + 1):
        new_block = Block(f"This is block {i}", my_blockchain.get_latest_block().hash)
        my_blockchain.add_block(new_block)

    # Print the blockchain
    for index, block in enumerate(my_blockchain.chain):
        print(f"Block {index}:")
        print(f"  Timestamp: {block.timestamp}")
        print(f"  Data: {block.data}")
        print(f"  Previous Hash: {block.previous_hash}")
        print(f"  Hash: {block.hash}")
        print(f"  Nonce: {block.nonce}")
        print("")
    
    print(f"Is blockchain valid? {my_blockchain.is_chain_valid()}")

    print("--- TAMPERING WITH BLOCK 1 ---")
    # The hacker changes the record!
    my_blockchain.chain[1].data = "Hacked Transaction: Alice pays Bob 100 BTC"

    print(f"Is blockchain valid? {my_blockchain.is_chain_valid()}")


if __name__ == "__main__":
    main()


