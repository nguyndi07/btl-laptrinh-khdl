import numpy as np
import pandas as pd
from flask import Flask, render_template

app = Flask(__name__)


def doc_du_lieu():
    return pd.read_csv("ve_phim_hanh_dong_chieu_rap.csv", encoding="utf-8-sig")


def lam_sach(df):
    df = df.drop_duplicates()
    df = df.dropna(subset=["CustomerID", "InvoiceDate", "TotalAmount"])
    df = df[df["TotalAmount"] > 0].copy()
    df["InvoiceDate"] = pd.to_datetime(df["InvoiceDate"])
    return df


def tinh_rfm(df):
    ngay_moc = df["InvoiceDate"].max() + pd.Timedelta(days=1)
    rfm = df.groupby("CustomerID").agg(
        LanCuoi=("InvoiceDate", "max"),
        Frequency=("TransactionID", "nunique"),
        Monetary=("TotalAmount", "sum"),
    ).reset_index()
    rfm["Recency"] = (ngay_moc - rfm.pop("LanCuoi")).dt.days
    return rfm, ngay_moc


def chuan_hoa(rfm):
    gia_tri = np.log1p(rfm[["Recency", "Frequency", "Monetary"]].values)
    return (gia_tri - gia_tri.mean(axis=0)) / gia_tri.std(axis=0)


def gan_nhom(X, tam):
    kc = np.sqrt(((X[:, None, :] - tam[None, :, :]) ** 2).sum(axis=2))
    return np.argmin(kc, axis=1)


def cap_nhat_tam(X, nhan, tam_cu):
    tam_moi = []
    for j in range(len(tam_cu)):
        cac_diem = X[nhan == j]
        if len(cac_diem) > 0:
            tam_moi.append(cac_diem.mean(axis=0))
        else:
            tam_moi.append(tam_cu[j])
    return np.array(tam_moi)


def kmeans(X, k):
    rng = np.random.default_rng(42)
    nhan_tot, wcss_tot = None, None
    for lan in range(10):
        tam = X[rng.choice(len(X), k, replace=False)]
        for vong in range(100):
            nhan = gan_nhom(X, tam)
            tam_moi = cap_nhat_tam(X, nhan, tam)
            if np.allclose(tam, tam_moi):
                break
            tam = tam_moi
        wcss = np.sum((X - tam[nhan]) ** 2)
        if wcss_tot is None or wcss < wcss_tot:
            nhan_tot, wcss_tot = nhan, wcss
    return nhan_tot, wcss_tot


def tinh_silhouette(X, nhan):
    cac_diem = []
    for i in range(len(X)):
        kc = np.sqrt(np.sum((X - X[i]) ** 2, axis=1))
        cung_nhom = nhan == nhan[i]
        so_luong = np.sum(cung_nhom)
        if so_luong == 1:
            cac_diem.append(0)
            continue
        a = np.sum(kc[cung_nhom]) / (so_luong - 1)
        b = min(np.mean(kc[nhan == j]) for j in np.unique(nhan) if j != nhan[i])
        cac_diem.append((b - a) / max(a, b))
    return np.mean(cac_diem)


def dat_ten_nhom(rfm, nhan):
    rfm["Nhom"] = ["Nhóm " + str(j + 1) for j in nhan]
    tb = rfm.groupby("Nhom")[["Recency", "Frequency", "Monetary"]].mean()
    mo_ta = {}
    for ten, dong in tb.iterrows():
        r = "Mua gần đây" if dong["Recency"] < rfm["Recency"].mean() else "Lâu chưa mua"
        f = "mua thường xuyên" if dong["Frequency"] >= rfm["Frequency"].mean() else "ít mua"
        m = "chi nhiều" if dong["Monetary"] >= rfm["Monetary"].mean() else "chi ít"
        mo_ta[ten] = f"{r}, {f}, {m}"
    rfm["MoTa"] = rfm["Nhom"].map(mo_ta)
    return rfm


def so_sanh_nhom(df, rfm):
    bang = rfm.groupby("Nhom").agg(
        MoTa=("MoTa", "first"),
        SoKhach=("CustomerID", "count"),
        Recency=("Recency", "mean"),
        Frequency=("Frequency", "mean"),
        Monetary=("Monetary", "mean"),
        DoanhThu=("Monetary", "sum"),
    )
    bang["TyLeKhach"] = bang["SoKhach"] / bang["SoKhach"].sum() * 100
    bang["TyLeDoanhThu"] = bang["DoanhThu"] / bang["DoanhThu"].sum() * 100

    gd = df.merge(rfm[["CustomerID", "Nhom"]], on="CustomerID")
    gd["CoBapNuoc"] = np.where(gd["SnackAmount"] > 0, 100, 0)
    gd["MuaOnline"] = np.where(gd["Channel"] == "Ứng dụng/Web", 100, 0)
    hanh_vi = gd.groupby("Nhom").agg(
        SoVe=("Quantity", "mean"),
        BapNuoc=("CoBapNuoc", "mean"),
        Online=("MuaOnline", "mean"),
        DinhDang=("Format", lambda s: s.mode()[0]),
        Phim=("MovieTitle", lambda s: s.mode()[0]),
        ThanhPho=("City", lambda s: s.mode()[0]),
    )
    bang = bang.join(hanh_vi).sort_values("DoanhThu", ascending=False)
    return bang.round(1).reset_index()


def phan_tich():
    df = lam_sach(doc_du_lieu())
    rfm, ngay_moc = tinh_rfm(df)
    X = chuan_hoa(rfm)
    cac_k = [2, 3, 4, 5, 6, 7, 8]
    ds_nhan, ds_wcss, ds_sil = [], [], []
    for k in cac_k:
        nhan, wcss = kmeans(X, k)
        ds_nhan.append(nhan)
        ds_wcss.append(float(wcss))
        ds_sil.append(float(tinh_silhouette(X, nhan)))
    vi_tri = int(np.argmax(ds_sil))
    rfm = dat_ten_nhom(rfm, ds_nhan[vi_tri])
    nhom = so_sanh_nhom(df, rfm)
    khach = rfm.sort_values("Monetary", ascending=False)
    return {
        "tong": {
            "khach": len(rfm),
            "giao_dich": len(df),
            "doanh_thu": int(df["TotalAmount"].sum()),
            "ngay_moc": ngay_moc.strftime("%d/%m/%Y"),
            "k": cac_k[vi_tri],
        },
        "nhom": nhom.to_dict(orient="records"),
        "khach": khach.to_dict(orient="records"),
        "chon_k": {"k": cac_k, "wcss": ds_wcss, "sil": ds_sil},
    }


print("Dang phan cum, vui long doi...")
KET_QUA = phan_tich()


@app.route("/")
def trang_chu():
    return render_template("index.html", **KET_QUA)


if __name__ == "__main__":
    app.run()
