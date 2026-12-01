import json
import os
from config import sqs, url


def processar(pedido):
    if "requisicaoId" not in pedido:
        raise ValueError("mensagem sem requisicaoId")

    print(os.getpid(), "guia G-" + pedido["requisicaoId"], pedido.get("hospital"))


while True:
    resp = sqs.receive_message(
        QueueUrl=url,
        MaxNumberOfMessages=10,
        WaitTimeSeconds=10,
        MessageSystemAttributeNames=["ApproximateReceiveCount"]
    )

    for m in resp.get("Messages", []):
        try:
            processar(json.loads(m["Body"]))

            sqs.delete_message(
                QueueUrl=url,
                ReceiptHandle=m["ReceiptHandle"]
            )

        except Exception as e:
            print("falhou; volta para a fila:", e, m.get("Attributes"))