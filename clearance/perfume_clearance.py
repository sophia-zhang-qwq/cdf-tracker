import requests
import pandas as pd
import json

cookies = {'_fbp': 'fb.1.1792431898153.564461931710987429',
 '_ga': 'GA1.1.267948472.1792431904',
 'h5_cookies_agreement__604163145': '{%22necessary%22:true%2C%22feature%22:true%2C%22performance%22:true}',
 'cookies_agreement__604163145': '{%22necessary%22:true%2C%22feature%22:true%2C%22performance%22:true}',
 '_gcl_au': '1.1.850773732.1792431903',
 '_ga_GXZMXL96VN': 'GS2.1.s1798633781$o51$g1$t1798634143$j60$l0$h155398138',
 '_ga_GR528RWW2C': 'GS2.1.s1798633781$o11$g1$t1798634143$j60$l0$h96247964'}

headers = {'Accept': 'application/json, text/plain, */*',
 'Accept-Language': 'zh-CN,zh;q=0.9',
 'Connection': 'keep-alive',
 'Content-Type': 'application/json;charset=UTF-8',
 'Origin': 'https://www.cdf-beauty.com',
 'Referer': 'https://www.cdf-beauty.com/search?item=%7B%22firstCategoryId%22%3A3008%2C%22title%22%3A%22%E9%A6%99%E6%B0%B4%22%7D&topicId=1192358&soldOutShowType=3',
 'Sec-Fetch-Dest': 'empty',
 'Sec-Fetch-Mode': 'cors',
 'Sec-Fetch-Site': 'same-origin',
 'User-Agent': 'Mozilla/5.0 (Linux; Android 16; Pixel 10) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/157.0.0.0 '
               'Mobile Safari/537.36',
 'accept-version': '1.0.0',
 'app-key': 'h5sqBuyer_604158472',
 'app-version': '6.8.1',
 'cookieid': '8dde34a1-396d-0722-596e-75e441370463',
 'deviceid': '8dde34a1-396d-0722-596e-75e441370463',
 'sec-ch-ua': '"Not-A.Brand";v="99", "Google Chrome";v="157", "Chromium";v="157"',
 'sec-ch-ua-mobile': '?1',
 'sec-ch-ua-platform': '"Android"',
 'timestamp': '1798634144672',
 'ymt-pars': 'format=json&appid=71&accesstoken=2C5FBFA3CAB5CF65A9AEE6C0BA0B2D82F47732316D25192540545DFF8BDFF9C148FA46DA60C7A026EB021C1201CE1F2CF14470BC736A4895&userid=626699686&os=android&client=android&requestid=9c02d80f-9aa1-02e4-77b3-a446c49e04cc&idfa=e38dacf2-22ce-79ce-b7c1-910aca56b78f&imei=e38dacf2-22ce-79ce-b7c1-910aca56b78f&mchId=604163145&language=zh_TW'}

json_data = {'pageIndex': 1,
 'refreshProduct': True,
 'resultRec': True,
 'firstCategoryList': [3008],
 'partId': '1192358',
 'soldOutShowType': '3'}

# get home top-listed products for a given section (partId)
def get_home_products(part_id):

    url = "https://www.cdf-beauty.com/api/prod/shophomepartdata"

    params = {
        "PartId": part_id,
        "pageSize": 21,
        "tokenCode": "",
    }

    r = requests.get(
        url,
        params=params,
        headers=headers,
        cookies=cookies,
    )

    data = r.json()

    return data.get("list", [])

def products_to_df(products):
    rows = []
    for p in products:

        rows.append({

            "productId": p.get("id"),
            # sku

            #"brandName": p.get("brandName"),
            #"brandEnName": p.get("brandEnName"),
            "brandId": p.get("brandId"),
            "productName": p.get("name"),


            "price": p.get("price"),
            "originalPrice": p.get("originalPrice"),
            
            # discount
            "priceDiscount": p.get("priceDiscount"), #3.5折
            "activityDiscount": p.get("activityDiscount"), #3.5折
            "discount": p.get("discount"), # actualy price
            #"reducePrice": p.get("reducePrice"),
            #"futurePrice": p.get("futurePrice"),

            # 活动库存 vs 总库存
            "activityStock": p.get("activityStock"),
            "stock": p.get("stock"),

            # 销量, 限量
            "sellNum": p.get("sellNum"),
            #"limitNum": p.get("catalogInfo", {}).get("limitNum"),


            # promotion end time
            "timeLabel": p.get("timeLabel"),

            "activityId": p.get("activityId"),
            "activityProductId": p.get("activityProductId"),

            "categoryId": p.get("categoryId"),
            "thirdCategoryId": p.get("thirdCategoryId"),

             # product picture url
            "pictureUrl": p.get("pic"),
        })

    df = pd.DataFrame(rows)
    return df

# save home-preview skincare clearance products to csv
# 1134991 skincare
# 1134997 perfume 
# 1184472 grocery
print("=" * 60)
print("Home Preview")
print("=" * 60)
#home_products = get_home_products(1163497)
home_products = get_home_products(1192358)
grocery_products = get_home_products(1184472)
grocery_df = products_to_df(grocery_products)
grocery_df.to_csv(
    "home_preview_grocery.csv",
    index=False,
    encoding="utf-8-sig")
print("Saved: home_preview_grocery.csv\n")

print(f"Home preview: {len(home_products)} products")

home_df = products_to_df(home_products)
home_df.to_csv(
    "home_preview_perfume.csv",
    index=False,
    encoding="utf-8-sig")

print("Saved: home_preview_perfume.csv\n")

print("=" * 60)
print("Full Search")
print("=" * 60)

# use session for 1 request for all pages without closing
session = requests.Session()

all_products = []
page = 1
fetched = 0

while True:
    json_data["pageIndex"] = page

    response = session.post(
        'https://www.cdf-beauty.com/api/nodesearch/sqsearch',
        cookies=cookies,
        headers=headers,
        json=json_data
    )

    data = response.json()

    products = data.get("list", [])

    fetched += len(products)
    print(
        f"page {page}: "
        f"{len(products)} products "
        f"({fetched}/{data['count']} total)"
    )

    # 滑到底部 没有商品了
    if len(products) == 0:
        break

    all_products.extend(products)
    page += 1

print(
    f"商品数: {len(all_products)}/{data['count']} "
    f"(缺货 {data['count'] - len(all_products)} 个)"
)

# save all perfume clearance products to csv
search_df = products_to_df(all_products)
search_df.to_csv(
    "clearance_perfume.csv",
    index=False,
    encoding="utf-8-sig"
)

print("Saved: clearance_perfume.csv")

# Summary
print("\n" + "=" * 60)
print("Done")
print("=" * 60)

print(f"Home Preview : {len(home_products)} products")
print(f"Full Search  : {len(all_products)} products")

print("CSV Files")
print("  home_preview_perfume.csv")
print("  clearance_perfume.csv")