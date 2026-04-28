# Base image
FROM node:20-alpine

# Create app directory
WORKDIR /usr/src/app

# A wildcard is used to ensure both package.json AND package-lock.json are copied
COPY package*.json ./

# Install app dependencies
RUN npm install

# Bundle app source
COPY . .

# Creates a "dist" folder with the compiled code
RUN npm run build

# Expose port
EXPOSE 3000

# Start the server using the production build
CMD [ "node", "dist/main.js" ]
