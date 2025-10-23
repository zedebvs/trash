import asyncio
import datetime
import time
import os


async def async_input(prompt):
    return await asyncio.to_thread(input, prompt)

async def human_player(auction_obj):
    while datetime.datetime.now() < auction_obj.time_end:
        try:
            cost_str = await async_input("Ваша ставка: ")
            cost = int(cost_str)
            auction_obj.stavka("Человек", cost)
        except (ValueError, TypeError):
            print("Введите число")
        except Exception:
            break

async def sniper_bot(auction_obj):
    #print("Бот запущен")
    baalance = 1000
    while datetime.datetime.now() < auction_obj.time_end:
        time_remaining = (auction_obj.time_end - datetime.datetime.now()).total_seconds()

        if 0 < time_remaining < 0.1 and auction_obj.leader != "Бот" and auction_obj.cost < baalance:
            snipe_cost = auction_obj.cost + 1 #+ auction_obj.min_cost + 1 
            auction_obj.stavka("Бот", snipe_cost)
            print(f"Бот сделал ставку {snipe_cost} в последний момент")
            break 
        await asyncio.sleep(0.1)
        
        
def clear():
    os.system("cls || clear")

class auction():
    def __init__(self):
        self.product = None
        self.cost = 0
        self.time_end= None
        self.leader = None
        self.logs = []
        self.start()

    def start(self):
        self.product = str(input("Введите название продукта: "))
        self.cost = int(input("Введите стартовую цену: "))
        time_ = int(input("Введите время в секундах: "))
        self.time_end = datetime.datetime.now() + datetime.timedelta(seconds=time_)

    def auction_(self):
        clear()
        print(f"{'-'*50}\nЛот: {self.product}\nЛидер аукциона: {self.leader}\nКонец: {self.time_end}\nСтартовая цена: {self.cost}\nВремя до конца: {self.time_end - datetime.datetime.now()}\n{'-'*50}\nЛоги аукциона: {''.join(self.logs)}")
    
    def stavka(self, name, cost):
        self.logs.append(f"Пользователь {name} сделал ставку {cost} в {datetime.datetime.now()}\n")
        if cost > self.cost:
            self.cost = cost
            self.leader = name
            self.logs.append(f"Ставка принята\n")
        else:
            self.logs.append(f"Ставка отклонена\n")
        self.auction_()

    def end(self):
        print(f"Время закончилось! Победитель: {self.leader} забирает {self.product} за {self.cost}")
        

async def main():
    auc = auction()

    human_task = asyncio.create_task(human_player(auc))
    sniper_task = asyncio.create_task(sniper_bot(auc))

    while datetime.datetime.now() < auc.time_end:
        auc.auction_()
        await asyncio.sleep(1)
    auc.end()
    human_task.cancel()
    sniper_task.cancel()

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\nАукцион прерван.")



class auction_2():
    def __init__(self):
        self.product = None
        self.cost = 0
        self.time_end= None
        self.leader = None
        self.min_cost = 0
        self.step_time = 5
        self.logs = []
        self.start()

    def start(self):
        self.product = str(input("Введите название продукта: "))
        self.cost = int(input("Введите стартовую цену: "))
        time_ = int(input("Введите время в секундах: "))
        self.min_cost = int(input("Введите шаг ставки: "))
        self.step_time = int(input("Введите время для добавления в секундах: "))
        self.time_end = datetime.datetime.now() + datetime.timedelta(seconds=time_)

    def auction_(self):
        clear()
        print(f"{'-'*50}\nЛот: {self.product}\nЛидер аукциона: {self.leader}\nКонец: {self.time_end}\nСтартовая цена: {self.cost}\nВремя до конца: {self.time_end - datetime.datetime.now()}\n{'-'*50}\nЛоги аукциона: {''.join(self.logs)}")
    
    def stavka(self, name, cost):
        self.logs.append(f"Пользователь {name} сделал ставку {cost} в {datetime.datetime.now()}\n")
        if cost > self.cost and cost - self.cost >= self.min_cost and datetime.datetime.now() < self.time_end:
            self.cost = cost
            self.leader = name
            self.time_end += datetime.timedelta(seconds=self.step_time)
            self.logs.append(f"Ставка принята\n")
        else:
            self.logs.append(f"Ставка отклонена\n")
        self.auction_()

    def end(self):
        print(f"Время закончилось! Победитель: {self.leader} забирает {self.product} за {self.cost}")

async def main_2():
    auc = auction_2()

    human_task = asyncio.create_task(human_player(auc))
    sniper_task = asyncio.create_task(sniper_bot(auc))

    while datetime.datetime.now() < (auc.time_end + datetime.timedelta(seconds=1)):
        auc.auction_()
        await asyncio.sleep(1)
    auc.end()
    human_task.cancel()
    sniper_task.cancel()

asyncio.run(main_2())