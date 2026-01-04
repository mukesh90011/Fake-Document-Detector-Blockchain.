// SPDX-License-Identifier: MIT
pragma solidity ^0.8.0;

contract DocumentVerifier {
    // Yeh ek digital register hai jahan hum Hashes save karenge
    mapping(string => bool) private storedHashes;

    // 1. Hash Add karne ka function (University use karegi)
    function addHash(string memory _docHash) public {
        storedHashes[_docHash] = true;
    }

    // 2. Verify karne ka function (Company use karegi)
    // Agar hash mila toh TRUE dega, nahi mila toh FALSE
    function verifyHash(string memory _docHash) public view returns (bool) {
        return storedHashes[_docHash];
    }
}