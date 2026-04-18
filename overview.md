# overview.md

I want to create a simplified version of the **stock exchange**. The system has the following components and requirements:

1. The **exchange**:
   - Should be in `./exchange` folder and has 2 components: **matching engine** and **admin**
   - **matching engine** should be in `./exchange/engine` and have the following requirements:
     - Support 3 stocks: ACB, FPT and VCK. Each stock should have floor and ceiling prices, quantity and price steps. Prices are in VND ranging from 10000 to 100000.
     - Should have an endpoint to receive orders via FIX 4.4 protocol. As the orders come in, it should be routed to each stock matching engine to place to the order book and/or generate trades according to the standard order matching of the exchange. The exchange should support only limit and market orders.
     - Should have an endpoint to broadcast market data to clients. This should support clients to get the snapshot of the market (including floor and ceiling) before start receiving the updates.
   - **admin**: should be in `./exchange/admin` with the following requirements:
     - This is a web interface using ReactJS
     - Should be able to start and stop the market
     - Should be able to setup the above parameters for each stock (e.g: floor, ceiling, steps)
     - Should show the bids, asks, trades (current and history)
     - Should show the communication logs
     - Should show the number of clients connected to the exchange

2. The **client**:
   - Should be in `./client`
   - This is the web interface

**IMPORTANT** requirements:
- Use UV for package management
- Create an appropriate `.gitignore` file
- Always test each step carefully and thoroughly before implementing the next
- Always ask for clarification and implementation options
- Create a file `./progress.md` to keep track of the implementation plan
- Create a file `./test.md` to keep track of the testing

This is a comprehensive system. Do the thorough research on how an actual matching engine of an exchange works and how the FIX 4.4 works. Think carefully and thoroughly to come up with a comprehensive plan before implementing. Ask for clarification and brainstorm with me before implementing.