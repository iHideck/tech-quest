// SPDX-License-Identifier: MIT
pragma solidity ^0.8.20;

// だれでも 1 つの文を書き込める掲示板。最後に書き込んだ人のアドレスも残る
contract Board {
    string public message;
    address public author;

    function write(string calldata text) external {
        message = text;
        author = msg.sender;
    }
}
