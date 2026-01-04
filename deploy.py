from web3 import Web3
from solcx import compile_standard, install_solc
import json

# 1. Solidity Compiler install kar rahe hain
install_solc('0.8.0')

with open("./DocumentVerifier.sol", "r") as file:
    document_verifier_file = file.read()

# 2. Solidity Code ko Compile kar rahe hain
compiled_sol = compile_standard(
    {
        "language": "Solidity",
        "sources": {"DocumentVerifier.sol": {"content": document_verifier_file}},
        "settings": {
            "outputSelection": {
                "*": {"*": ["abi", "metadata", "evm.bytecode", "evm.sourceMap"]}
            }
        },
    },
    solc_version="0.8.0",
)

bytecode = compiled_sol["contracts"]["DocumentVerifier.sol"]["DocumentVerifier"]["evm"]["bytecode"]["object"]
abi = json.loads(compiled_sol["contracts"]["DocumentVerifier.sol"]["DocumentVerifier"]["metadata"])["output"]["abi"]

# 3. Ganache Blockchain se connect kar rahe hain
w3 = Web3(Web3.HTTPProvider("http://127.0.0.1:7545"))
chain_id = 1337

# ------------------------------------------------------------------
# YAHAN AAPKO APNI DETAILS DALNI HAIN (GANACHE SE DEKH KAR)
# ------------------------------------------------------------------
my_address = "0x76bbd416dFF3de865eb73b5Bb22748dF35e22383"
private_key = "0xc5a983732dc7c6cd7d67a31f49591220e08994078a57c1e52094dd8e0c0b4770"
# ------------------------------------------------------------------

# 4. Contract Deploy kar rahe hain
DocumentVerifier = w3.eth.contract(abi=abi, bytecode=bytecode)

# Transaction bana rahe hain
nonce = w3.eth.get_transaction_count(my_address)
transaction = DocumentVerifier.constructor().build_transaction({
    "chainId": chain_id,
    "from": my_address,
    "nonce": nonce
})

# Transaction sign kar rahe hain (Private Key se)
signed_txn = w3.eth.account.sign_transaction(transaction, private_key=private_key)

# Blockchain par bhej rahe hain
print("Deploying Contract...")
tx_hash = w3.eth.send_raw_transaction(signed_txn.raw_transaction)
tx_receipt = w3.eth.wait_for_transaction_receipt(tx_hash)

print("Badhai ho! Contract Deploy ho gaya!")
print("Contract Address:", tx_receipt.contractAddress)

# Address aur ABI ko file mein save kar rahe hain taaki baad mein use kar sakein
data = {
    "abi": abi,
    "contract_address": tx_receipt.contractAddress
}
with open("contract_data.json", "w") as outfile:
    json.dump(data, outfile)