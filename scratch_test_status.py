import urllib.request
import urllib.error

url = 'http://localhost:8000/api/v1/integrations/status'
print('Requesting:', url)
try:
    req = urllib.request.Request(url)
    res = urllib.request.urlopen(req)
    print("Response Code:", res.getcode())
    print("Response Body:", res.read().decode())
except urllib.error.HTTPError as e:
    print("HTTP Error Code:", e.code)
    print("HTTP Error Body:", e.read().decode())
except Exception as e:
    print("Other Error:", e)
