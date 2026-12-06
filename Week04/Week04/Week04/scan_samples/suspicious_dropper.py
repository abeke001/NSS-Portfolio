import base64, socket
payload = base64.b64decode('cHJpbnQoMSk=')
exec(payload)
