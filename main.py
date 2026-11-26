from fastapi import FastAPI

app = FastAPI(title="Online do'kon")


@app.get("/")
def bosh_sahifa():
    return {"xabar": "Online do'kon API ishlayapti"}