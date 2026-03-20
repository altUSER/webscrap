import scrapy
from scrapy import Selector
from habr.items import HabrItem


class HabrspiderSpider(scrapy.Spider):
    name = "habrspider"
    allowed_domains = ["habr.com"]
    start_urls = ["https://habr.com"]

    def parse(self, response):
        root = Selector(response)
        articles = root.xpath('//article[@class="tm-articles-list__item"]')

        for article in articles:
            item = HabrItem()
            item['url'] = article.xpath('.//h2[@class="tm-title tm-title_h2"]/a/@href').get()
            item['title'] = article.xpath('.//h2[@class="tm-title tm-title_h2"]/a/span/text()').extract()[0]
            item['author'] = article.xpath('.//a[@class="tm-user-info__username"]/text()').extract()[0]
            item['votes'] = article.xpath('.//div[@class="tm-votes-meter tm-data-icons__item"]/span/text()').extract()[0]

            # print(article.xpath('.//h2[@class="tm-title tm-title_h2"]/a/@href').get())
            # print(article.xpath('.//h2[@class="tm-title tm-title_h2"]/a/span/text()').extract()[0])
            # print(article.xpath('.//a[@class="tm-user-info__username"]/text()').extract()[0])
            # print(int(article.xpath('.//div[@class="tm-votes-meter tm-data-icons__item"]/span/text()').extract()[0]))
            # print()

            yield item