import scrapy


class PanoramaSpider(scrapy.Spider):
    name = "panorama"
    allowed_domains = ["panorama.pub"]
    start_urls = ["https://panorama.pub"]

    def parse(self, response):
        for url in response.xpath('/html/body/div[3]/div/div/div[2]/ul/li'):
            print(url.xpath('a/@href').get())
        pass
