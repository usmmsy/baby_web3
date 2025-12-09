from flask import Flask, jsonify, request
from first_chain import Blockchain, Block # Import your classes

# 1. Instantiate the Node
app = Flask(__name__)

# 2. Instantiate the Blockchain
blockchain = Blockchain(difficulty=4)

# 3. Define a Route (An Endpoint)
# This is for "GET /chain". It's like a browser visiting a webpage.
@app.route('/chain', methods=['GET'])
def get_chain():
    chain_data = []
    for block in blockchain.chain:
        chain_data.append(block.__dict__) # __dict__ is a quick way to get vars
    
    response = {
        'chain': chain_data,
        'length': len(blockchain.chain)
    }
    return jsonify(response), 200

@app.route('/mine_block', methods=['POST'])
def mine_block():
    # 1. Get the last block to help create the new one
    previous_block = blockchain.get_latest_block()
    
    # 2. Create the new block
    # (In a real app, we'd get this data from the user's request)
    new_data = f"Block #{len(blockchain.chain)} mined via Web!"
    new_block = Block(new_data, previous_block.hash)
    
    # 3. Add it (This triggers the heavy lifting/mining!)
    blockchain.add_block(new_block)
    
    # 4. Return success message
    response = {
        'message': 'Block Mined!',
        'index': len(blockchain.chain) - 1,
        'hash': new_block.hash,
        'data': new_block.data,
        'nonce': new_block.nonce
    }
    return jsonify(response), 201

@app.route('/nodes/register', methods=['POST'])
def register_nodes():
    values = request.get_json() # Expecting { "nodes": ["http://127.0.0.1:5001"] }
    nodes = values.get('nodes')
    
    if nodes is None:
        return "Error: Please supply a valid list of nodes", 400

    for node in nodes:
        blockchain.register_node(node)

    return jsonify(message='New nodes have been added', total_nodes=list(blockchain.nodes)), 201

@app.route('/nodes/resolve', methods=['GET'])
def consensus():
    replaced = blockchain.resolve_conflicts()

    if replaced:
        response = {
            'message': 'Our chain was replaced',
            'new_chain': [block.__dict__ for block in blockchain.chain]
        }
    else:
        response = {
            'message': 'Our chain is authoritative',
            'chain': [block.__dict__ for block in blockchain.chain]
        }

    return jsonify(response), 200

# 4. Run the server
if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5001)