module AuxiliaryFunctions

    function encodePolynomial(base::BigInt, array::Vector{BigInt})::BigInt
        return sum(x -> base^x , array)
    end

    function getFrequency(rep::BigInt, base::BigInt, index::BigInt, array::Vector{BigInt})::BigInt
        return floor(rep/array[index]) % base
    end
    
end

module Main

    numbers::Vector{BigInt} = parse.(BigInt, eachline("numbers.txt"))


end