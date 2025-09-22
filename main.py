import asyncio
import logging
import lighter
import json

logging.basicConfig(level=logging.DEBUG)

BASE_URL = "https://mainnet.zklighter.elliot.ai"
API_KEY_PRIVATE_KEY = ""
ACCOUNT_INDEX = 111076
API_KEY_INDEX = 2

def trim_exception(e: Exception) -> str:
    return str(e).strip().split("\n")[-1]

async def main():
    # Initialize configuration and clients
    configuration = lighter.Configuration(BASE_URL)
    api_client = lighter.ApiClient(configuration)
    transaction_api = lighter.TransactionApi(api_client)

    # Initialize signer client
    client = lighter.SignerClient(
        url=BASE_URL,
        private_key=API_KEY_PRIVATE_KEY,
        account_index=ACCOUNT_INDEX,
        api_key_index=API_KEY_INDEX
    )

    # Check client connection
    err = client.check_client()
    if err is not None:
        print(f"CheckClient error: {trim_exception(err)}")
        return

    # use next nonce for getting nonces
    next_nonce = await transaction_api.next_nonce(account_index=ACCOUNT_INDEX, api_key_index=API_KEY_INDEX)
    nonce_value = next_nonce.nonce

    # Sign order
    bid_tx_info, error = client.sign_create_order(
        market_index=0,
        client_order_index=0,  # Different unique identifier
        base_amount=116,
        price=418000,
        is_ask=False,
        order_type=client.ORDER_TYPE_LIMIT,
        time_in_force=client.ORDER_TIME_IN_FORCE_GOOD_TILL_TIME,
        reduce_only=False,
        trigger_price=0,
        nonce=nonce_value
    )
    nonce_value += 1

    if error is not None:
        print(f"Error signing second order (first batch): {trim_exception(error)}")
        return

    tx_types = json.dumps([client.TX_TYPE_CREATE_ORDER])
    tx_infos = json.dumps([bid_tx_info])

    try:
        tx_hashes = await transaction_api.send_tx_batch(tx_types=tx_types, tx_infos=tx_infos)
        print(f"Batch transaction successful: {tx_hashes}")
    except Exception as e:
        print(f"Error sending batch transaction 2: {trim_exception(e)}")

    # Clean up
    await client.close()
    await api_client.close()

# Run the async main function
if __name__ == "__main__":
    asyncio.run(main())




